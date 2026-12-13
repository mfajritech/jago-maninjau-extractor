from shapely.geometry import box
from shapely.ops import unary_union


def rekonstruksi_poligon(polygons, overlap=90):
    polygons = list(polygons)
    merged = []

    while polygons:  # Node 1
        current = polygons.pop(0)  # Node 2
        merge_ids = []

        for i, other in enumerate(polygons):  # Node 3
            if current.intersects(other):  # Node 4
                inter_shape = current.intersection(other)  # Node 5
                inter_area = inter_shape.area
                min_area = min(other.area, current.area)
                is_nested, is_split = False, False

                if min_area > 0 and (inter_area / min_area) > 0.75:  # Node 6
                    is_nested = True  # Node 7
                else:
                    minx, miny, maxx, maxy = inter_shape.bounds  # Node 8
                    inter_w = maxx - minx
                    inter_h = maxy - miny

                    if (overlap - 15 <= inter_w <= overlap + 15) or (
                        overlap - 15 <= inter_h <= overlap + 15
                    ):  # Node 9
                        is_split = True  # Node 10

                if is_nested or is_split:  # Node 11
                    merge_ids.append(i)  # Node 12

        if merge_ids:  # Node 13
            to_merge = [current]  # Node 14
            for i in sorted(merge_ids, reverse=True):
                to_merge.append(polygons[i])
                polygons.pop(i)

            new_poly = unary_union(to_merge).buffer(0)
            polygons.insert(0, new_poly)
        else:
            merged.append(current)  # Node 15

    return merged  # Node 16


if __name__ == "__main__":
    tests = [
        ("T1", "Daftar kosong", [], 0),
        ("T2", "Satu poligon tunggal", [box(0, 0, 100, 100)], 1),
        ("T3", "Dua poligon terpisah jauh", [box(0, 0, 100, 100), box(500, 500, 600, 600)], 2),
        ("T4", "Duplikasi bersarang (nested)", [box(0, 0, 100, 100), box(10, 10, 90, 90)], 1),
        ("T5", "Objek terpotong batas window (split)", [box(0, 0, 640, 100), box(550, 0, 1190, 100)], 1),
        ("T6", "Dua objek bersinggungan kecil", [box(0, 0, 100, 100), box(80, 80, 180, 180)], 2),
        ("T7", "Gabungan nested dan split",
         [box(0, 0, 100, 100), box(10, 10, 90, 90), box(20, 0, 200, 50)], 1),
        ("T8", "Penggabungan berantai 3 subcitra",
         [box(0, 0, 640, 100), box(550, 0, 1190, 100), box(1100, 0, 1740, 100)], 1),
    ]

    failed = []
    print(f"{'ID':<4} | {'Skenario':<38} | {'EO':<3} | {'AO':<3} | Status")
    print("-" * 64)
    for test_id, scenario, inputs, expected in tests:
        actual = len(rekonstruksi_poligon(inputs))
        passed = actual == expected
        if not passed:
            failed.append(test_id)
        print(f"{test_id:<4} | {scenario:<38} | {expected:<3} | {actual:<3} | {'VALID' if passed else 'GAGAL'}")

    assert not failed, f"Pengujian gagal: {failed}"
    print("\nSemua pengujian lolos.")