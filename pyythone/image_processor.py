import os
import time
from PIL import Image
from multiprocessing import Pool, cpu_count
import glob

def process_image(args):
    input_path, output_path = args
    with Image.open(input_path) as img:
        rotated = img.rotate(-90, expand=True)
        resized = rotated.resize((800, 600), Image.Resampling.LANCZOS)
        grayscale = resized.convert('L')
        grayscale.save(output_path, 'JPEG', quality=95)
    return 0

def create_test_images(num_images=10, size=(1920, 1080)):
    from PIL import Image, ImageDraw
    import random
    test_dir = "test_images"
    os.makedirs(test_dir, exist_ok=True)
    created_files = []
    for i in range(num_images):
        img = Image.new('RGB', size, color=(
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255)
        ))
        draw = ImageDraw.Draw(img)
        draw.rectangle([50, 50, 150, 150], fill=(255, 0, 0))
        draw.text((200, 200), f"Image {i}", fill=(255, 255, 255))
        filename = f"img_{i}.jpg"
        filepath = os.path.join(test_dir, filename)
        img.save(filepath, 'JPEG', quality=95)
        created_files.append(filepath)
    return created_files

def process_sequential(image_files, output_dir="processed"):
    os.makedirs(output_dir, exist_ok=True)
    tasks = [(img_file, os.path.join(output_dir, f"out_{os.path.basename(img_file)}")) for img_file in image_files]
    start_time = time.time()
    for task in tasks:
        process_image(task)
    return time.time() - start_time

def process_parallel(image_files, output_dir="processed", num_workers=None):
    os.makedirs(output_dir, exist_ok=True)
    if num_workers is None:
        num_workers = min(cpu_count(), len(image_files))
    tasks = [(img_file, os.path.join(output_dir, f"out_{os.path.basename(img_file)}")) for img_file in image_files]
    start_time = time.time()
    with Pool(processes=num_workers) as pool:
        pool.map(process_image, tasks)
    return time.time() - start_time

def main():
    image_files = glob.glob("*.jpg") + glob.glob("*.jpeg") + glob.glob("*.JPG") + glob.glob("*.JPEG")
    if not image_files:
        image_files = create_test_images(8)
    
    print(f"Найдено {len(image_files)} изображений\n")
    
    seq_time = process_sequential(image_files, "processed_seq")
    print(f"Последовательная обработка: {seq_time:.2f} секунд")
    
    par_time = process_parallel(image_files, "processed_par")
    print(f"Параллельная обработка: {par_time:.2f} секунд")

if __name__ == "__main__":
    main()