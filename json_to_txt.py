import glob
import json
import os
import shutil


def convert_json_file(json_path, txt_path, class_mapping):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    img_width = data.get("imageWidth")
    img_height = data.get("imageHeight")

    if not img_width or not img_height:
        print(f"[SKIP] Dimensi gambar tidak valid: {json_path}")
        return False

    yolo_lines = []
    for shape in data.get("shapes", []):
        label = shape.get("label")
        if label not in class_mapping:
            continue

        class_id = class_mapping[label]
        points = shape.get("points", [])
        shape_type = shape.get("shape_type", "polygon")

        if shape_type == "rectangle" and len(points) == 2:
            (x1, y1), (x2, y2) = points
            points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        elif shape_type != "polygon":
            continue

        norm_points = []
        for x, y in points:
            nx = max(0.0, min(1.0, x / img_width))
            ny = max(0.0, min(1.0, y / img_height))
            norm_points.append(f"{nx:.6f} {ny:.6f}")

        if len(norm_points) >= 3:
            yolo_lines.append(f"{class_id} " + " ".join(norm_points))

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(yolo_lines))

    return True


def convert_folder(json_dir, output_dir, class_mapping):
    os.makedirs(output_dir, exist_ok=True)
    json_files = glob.glob(os.path.join(json_dir, "*.json"))

    if not json_files:
        print(f"Tidak ada file JSON ditemukan di: {json_dir}")
        return

    converted = 0
    for json_path in json_files:
        base_name = os.path.splitext(os.path.basename(json_path))[0]
        txt_path = os.path.join(output_dir, f"{base_name}.txt")
        if convert_json_file(json_path, txt_path, class_mapping):
            converted += 1

    print(f"Selesai: {converted} dari {len(json_files)} file berhasil dikonversi ke '{output_dir}'.")


def convert_yolo_splits(dataset_dir, output_dir, class_mapping):
    splits = ["train", "val", "test"]

    for split in splits:
        split_dir = os.path.join(dataset_dir, split)
        if not os.path.exists(split_dir):
            continue

        dest_img_dir = os.path.join(output_dir, "images", split)
        dest_lbl_dir = os.path.join(output_dir, "labels", split)
        os.makedirs(dest_img_dir, exist_ok=True)
        os.makedirs(dest_lbl_dir, exist_ok=True)

        json_files = glob.glob(os.path.join(split_dir, "*.json"))
        converted = 0

        for json_path in json_files:
            base_name = os.path.splitext(os.path.basename(json_path))[0]

            img_path = None
            for ext in (".png", ".jpg", ".jpeg"):
                candidate = os.path.join(split_dir, f"{base_name}{ext}")
                if os.path.exists(candidate):
                    img_path = candidate
                    break

            if not img_path:
                print(f"[SKIP] Pasangan gambar tidak ditemukan untuk: {json_path}")
                continue

            shutil.copy(img_path, os.path.join(dest_img_dir, os.path.basename(img_path)))
            txt_path = os.path.join(dest_lbl_dir, f"{base_name}.txt")

            if convert_json_file(json_path, txt_path, class_mapping):
                converted += 1

        print(f"[{split.upper()}] {converted} pasang gambar dan label berhasil disusun.")


if __name__ == "__main__":
    # Isi dengan path folder sumber yang berisi file .json hasil anotasi AnyLabeling
    INPUT_DIR = ""

    # Isi dengan path folder tujuan penyimpanan file label .txt format YOLO
    OUTPUT_DIR = ""

    # Pemetaan nama label kelas ke ID numerik YOLO (dimulai dari 0)
    CLASS_MAPPING = {
        "KJA": 0,
    }

    # --- Pilih salah satu mode pemanggilan di bawah ini (hapus tanda # untuk menjalankan) ---

    # Mode 1: Konversi satu folder berisi file .json menjadi file .txt di folder output
    # convert_folder(INPUT_DIR, OUTPUT_DIR, CLASS_MAPPING)

    # Mode 2: Konversi sekaligus menyusun struktur folder YOLO (images/ & labels/ untuk train, val, test)
    # convert_yolo_splits(INPUT_DIR, OUTPUT_DIR, CLASS_MAPPING)