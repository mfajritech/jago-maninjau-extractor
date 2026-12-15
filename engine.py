import os
import time
import rasterio
from rasterio.windows import Window
import numpy as np
import cv2 as cv
from ultralytics import YOLO
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union
from paths import path_resource, path_data
from rasterio.enums import Resampling


def jalankan_engine(path_tiff, callback):
    total_start = time.perf_counter()

    model = YOLO(path_resource('model/yolo11m.pt'))
    model_ready = time.perf_counter()

    polygons = []
    merged = []
    window_count = 0

    with rasterio.open(path_tiff) as src:
        height, width = src.height, src.width
        window_size = 640
        overlap = 90

        print(f"Berhasil memuat gambar, dengan ukuran {width}x{height}")

        total_windows = 0
        for y in range(0, height, window_size - overlap):
            for x in range(0, width, window_size - overlap):
                total_windows += 1
                if x + window_size >= width:
                    break
            if y + window_size >= height:
                break

        infer_start = time.perf_counter()

        for y in range(0, height, window_size - overlap):
            for x in range(0, width, window_size - overlap):

                window_count += 1

                window = Window(col_off=x, row_off=y, width=window_size, height=window_size)

                tile = src.read(window=window)
                tile = np.transpose(tile, (1, 2, 0))

                if tile.shape[2] >= 3:
                    tile = cv.cvtColor(tile[:, :, :3], cv.COLOR_RGB2BGR)

                print(f"memulai inferensi pada window ke ({x}, {y})")

                results = model(tile, conf=0.5, iou=0.5, retina_masks=True, verbose=False)

                result = results[0]

                detection_count = 0

                if result.masks is not None:
                    masks = result.masks.data.cpu().numpy()
                    detection_count = len(masks)

                    for i, mask in enumerate(masks):
                        mask = (mask * 255).astype(np.uint8)
                        num_labels, labels = cv.connectedComponents(mask)
                        if num_labels > 2:
                            max_area = 0
                            max_label = 0

                            for j in range(1, num_labels):
                                area = np.sum(labels == j)
                                if area >= max_area:
                                    max_area = area
                                    max_label = j

                            mask = np.where(labels == max_label, 255, 0).astype(np.uint8)

                        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

                        for contour in contours:
                            contour = contour.squeeze()

                            if contour.ndim == 2 and len(contour) >= 3:
                                global_contour = contour + np.array([window.col_off, window.row_off])

                                poly = Polygon(global_contour)
                                if not poly.is_valid:
                                    poly = poly.buffer(0)

                                polygons.append(poly)

                callback({
                    "fase": "inferensi",
                    "ke": window_count,
                    "total": total_windows,
                    "x": x,
                    "y": y,
                    "deteksi": detection_count,
                    "gambar": result.plot(),
                })

                if x + window_size >= width:
                    break
            if y + window_size >= height:
                break

    infer_end = time.perf_counter()

    print(f"Selesai melakukan inferensi. ditemukan {len(polygons)} objek KJA pada seluruh {window_count} window sebelum dilakukan rekonstruksi")
    count_before = len(polygons)
    print(f"Memulai rekonstruksi...")
    callback({"fase": "rekonstruksi"})

    while polygons:
        current = polygons.pop(0)
        merge_ids = []

        for i, other in enumerate(polygons):
            if current.intersects(other):
                inter_shape = current.intersection(other)
                inter_area = inter_shape.area
                min_area = min(other.area, current.area)

                is_nested, is_split = False, False

                if min_area > 0 and (inter_area / min_area) > 0.75:
                    is_nested = True
                else:
                    minx, miny, maxx, maxy = inter_shape.bounds

                    inter_w = maxx - minx
                    inter_h = maxy - miny

                    if (overlap - 15 <= inter_w <= overlap + 15) or (overlap - 15 <= inter_h <= overlap + 15):
                        is_split = True

                if is_nested or is_split:
                    merge_ids.append(i)

        if merge_ids:
            to_merge = [current]

            for i in sorted(merge_ids, reverse=True):
                to_merge.append(polygons[i])
                polygons.pop(i)

            new_poly = unary_union(to_merge).buffer(0)

            polygons.insert(0, new_poly)
        else:
            merged.append(current)

    rebuild_end = time.perf_counter()

    print("Selesai")
    print(f"Hasil akhir ditemukan: {len(merged)} unit KJA")

    print(f"Proses Georeferensi dan ekspor..")
    callback({"fase": "ekspor"})

    polygons = merged

    with rasterio.open(path_tiff) as src:
        transform = src.transform
        crs = src.crs

        max_dim = 4096
        scale = min(1.0, max_dim / max(width, height))
        out_h, out_w = int(height * scale), int(width * scale)

        map_image = src.read(
            out_shape=(src.count, out_h, out_w),
            resampling=Resampling.bilinear,
        )
        map_image = np.ascontiguousarray(np.transpose(map_image[:3], (1, 2, 0)))

    flattened_polygons = []
    for poly in polygons:
        if poly.geom_type == 'MultiPolygon':
            flattened_polygons.extend(list(poly.geoms))
        elif poly.geom_type == 'Polygon':
            flattened_polygons.append(poly)

    polygons = flattened_polygons
    
    line_thickness = max(2, int(round(2 * (max(out_w, out_h) / 1600))))

    for poly in polygons:
        points = (np.array(poly.exterior.coords) * scale).astype(np.int32)
        cv.polylines(
            map_image,
            [points],
            isClosed=True,
            color=(255, 0, 0),
            thickness=line_thickness,
            lineType=cv.LINE_AA, 
        )

    geo_polygons = []

    for poly in polygons:
        x_pixels, y_pixels = poly.exterior.coords.xy

        x_geo, y_geo = rasterio.transform.xy(transform, y_pixels, x_pixels)

        geo_poly = Polygon(zip(x_geo, y_geo))
        geo_polygons.append(geo_poly)

    gdf = gpd.GeoDataFrame(geometry=geo_polygons, crs=crs)

    gdf_utm = gdf.to_crs(epsg=32747)

    gdf['luas_m2'] = gdf_utm.geometry.area

    centroids_utm = gdf_utm.geometry.centroid
    centroids_deg = centroids_utm.to_crs(crs)

    gdf['koordinat_x'] = centroids_deg.x
    gdf['koordinat_y'] = centroids_deg.y
    gdf['id_kja'] = gdf.index

    result_dir = path_data("temp")
    os.makedirs(result_dir, exist_ok=True)
    geojson_path = os.path.join(result_dir, "hasil_kja.geojson")
    csv_path = os.path.join(result_dir, "hasil_kja.csv")
    gdf.to_file(geojson_path, driver="GeoJSON")
    gdf.to_csv(csv_path, index=False)

    total_end = time.perf_counter()


    model_time = model_ready - total_start
    infer_time = infer_end - infer_start
    rebuild_time = rebuild_end - infer_end
    export_time = total_end - rebuild_end
    total_time = total_end - total_start

    print("================== SELESAI ==================")
    print(f"Waktu Pemuatan Model            : {model_time:.2f} detik")
    print(f"Waktu Sliding Window & Inferensi: {infer_time:.2f} detik")
    print(f"Waktu Rekonstruksi Poligon      : {rebuild_time:.2f} detik")
    print(f"Waktu Georeferensi & Ekspor     : {export_time:.2f} detik")
    print(f"TOTAL WAKTU PEMROSESAN SISTEM   : {total_time:.2f} detik ({total_time / 60:.2f} menit)")
    print("=============================================")

    rows = []
    for i, poly in enumerate(polygons):
        centroid = poly.centroid
        rows.append((
            i,
            f"{gdf['koordinat_x'].iloc[i]:.6f}, {gdf['koordinat_y'].iloc[i]:.6f}",
            f"{int(centroid.x)}, {int(centroid.y)}",
            f"{gdf['luas_m2'].iloc[i]:.1f} m2",
        ))

    callback({
        "fase": "selesai",
        "path_geojson": geojson_path,
        "path_csv": csv_path,
        "jumlah": len(gdf),
        "sebelum": count_before,
        "luas_total": gdf['luas_m2'].sum(),
        "durasi_inferensi": infer_time,
        "durasi_total": total_time,
        "baris": rows,
        "peta": map_image,
    })