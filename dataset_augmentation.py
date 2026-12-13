import glob
import json
import os
import shutil


def convert_json_to_yolo_txt(json_path, txt_path, class_mapping):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    img_w = data.get("imageWidth")
    img_h = data.get("imageHeight")

    if not img_w or not img_h:
        print(f"[SKIP] Dimensi gambar tidak ditemukan di: {json_path}")
        return False

    yolo_lines = []
    for shape in data.get("shapes", []):
        label = shape.get("label")
        if label not in class_mapping:
            continue

        class_id = class_mapping[label]
        points = shape.get("points", [])

        norm_points = []
        for x, y in points:
            nx = max(0.0, min(1.0, x / img_w))
            ny = max(0.0, min(1.0, y / img_h))
            norm_points.append(f"{nx:.6f} {ny:.6f}")

        if norm_points:
            line = f"{class_id} " + " ".join(norm_points)
            yolo_lines.append(line)

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(yolo_lines))

    return True


def convert_existing_splits(input_dir, output_dir, class_mapping):
    splits = ["train", "val", "test"]

    print("Memulai konversi JSON ke TXT dan penyusunan folder YOLO...\n")

    for split in splits:
        split_input_dir = os.path.join(input_dir, split)

        if not os.path.exists(split_input_dir):
            print(f"[WARNING] Folder '{split}' tidak ditemukan di {input_dir}, dilewati.")
            continue

        dest_img_dir = os.path.join(output_dir, "images", split)
        dest_lbl_dir = os.path.join(output_dir, "labels", split)
        os.makedirs(dest_img_dir, exist_ok=True)
        os.makedirs(dest_lbl_dir, exist_ok=True)

        json_files = glob.glob(os.path.join(split_input_dir, "*.json"))
        print(f"Memproses folder '{split.upper()}' ({len(json_files)} file JSON)...")

        count = 0
        for json_path in json_files:
            base_name = os.path.splitext(os.path.basename(json_path))[0]

            img_path = None
            for ext in [".png", ".jpg", ".jpeg"]:
                temp_path = os.path.join(split_input_dir, f"{base_name}{ext}")
                if os.path.exists(temp_path):
                    img_path = temp_path
                    break

            if not img_path:
                print(f"[SKIP] Gambar tidak ditemukan untuk: {json_path}")
                continue

            shutil.copy(img_path, os.path.join(dest_img_dir, os.path.basename(img_path)))

            txt_path = os.path.join(dest_lbl_dir, f"{base_name}.txt")
            if convert_json_to_yolo_txt(json_path, txt_path, class_mapping):
                count += 1

        print(f"-> Selesai {split.upper()}: {count} pasang data berhasil dipindahkan.\n")

    print(f"[SELESAI] Struktur YOLO siap pakai dibuat di folder: '{output_dir}/'")


def convert_anylabeling_to_yolo_seg(json_dir, output_dir, class_mapping):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    json_files = glob.glob(os.path.join(json_dir, "*.json"))

    if not json_files:
        print(f"Tidak ada file JSON di folder {json_dir}")
        return

    for json_file in json_files:
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        img_w = data.get("imageWidth")
        img_h = data.get("imageHeight")

        if not img_w or not img_h:
            print(f"Melewati {json_file}: Dimensi gambar tidak ditemukan.")
            continue

        txt_name = os.path.splitext(os.path.basename(json_file))[0] + ".txt"
        txt_path = os.path.join(output_dir, txt_name)

        with open(txt_path, "w", encoding="utf-8") as txt_file:
            for shape in data.get("shapes", []):
                label = shape.get("label")

                if label not in class_mapping:
                    print(f"Warning: Label '{label}' di {txt_name} tidak ada di pengaturan. Dilewati.")
                    continue

                class_id = class_mapping[label]
                points = shape.get("points")
                shape_type = shape.get("shape_type")

                norm_points = []

                if shape_type == "polygon":
                    for x, y in points:
                        nx = max(0.0, min(1.0, x / img_w))
                        ny = max(0.0, min(1.0, y / img_h))
                        norm_points.append(f"{nx:.6f} {ny:.6f}")

                elif shape_type == "rectangle":
                    (x1, y1), (x2, y2) = points
                    poly_points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
                    for x, y in poly_points:
                        nx = max(0.0, min(1.0, x / img_w))
                        ny = max(0.0, min(1.0, y / img_h))
                        norm_points.append(f"{nx:.6f} {ny:.6f}")

                else:
                    continue

                if norm_points:
                    line = f"{class_id} " + " ".join(norm_points) + "\n"
                    txt_file.write(line)

    print(f"Konversi selesai! Berhasil memproses {len(json_files)} file.")

# Isi dengan path folder sumber yang berisi file .json hasil anotasi AnyLabeling
JSON_DIR = ""

# Isi dengan path folder tujuan hasil augmentasi
OUTPUT_DIR = ""

CLASSES = {
    "KJA": 0,
}

if __name__ == "__main__":
    convert_anylabeling_to_yolo_seg(JSON_DIR, OUTPUT_DIR, CLASSES)