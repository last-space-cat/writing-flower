from PIL import Image, ImageOps
import torch
import numpy as np
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

MODEL_NAME = "raxtemur/trocr-base-ru"

processor = TrOCRProcessor.from_pretrained(MODEL_NAME)
model = VisionEncoderDecoderModel.from_pretrained(MODEL_NAME)

device = "cuda" if torch.cuda.is_available() else "cpu" #выясняем, выполняются операции на GPU или CPU
print(f"Используется: {device}")
model.to(device) #загружаем модель на соответствующее устройство
model.eval() #переводим модель в режим, подходящий для инференса вместо обучения

def find_lines(image_path):
    image = Image.open(image_path) #открываем изображение
    image = ImageOps.grayscale(image) #конвертируем в чёрно-белый формат

    image_array = np.array(image) #делаем из изображения массив чисел
    binary = image_array < 220 #делаем из массива чисел массив значений 0 для светлых и 1 для темных пикселей
    dark_count = np.sum(binary, axis=1) #считаем число темных пикселей в каждой строке изображения
    lower_bound = max(2, int(image.width*0.001)) #определяем условие, при котором строка считается содержащей текст
    rows_with_writing = np.where(dark_count > lower_bound)[0] #определяем строки, соответствующие условию

    if len(rows_with_writing) == 0:
        return [] #проверяем, что изображение не пустое

    lines = [] #создаём массив для пар чисел - начал и концов строк текста

    row_start = rows_with_writing[0] #переменная для начала строки текста
    row_end = rows_with_writing[0] #переменная для конца строки текста

    #в цикле выделяем строки текста, разделенные не менее чем 5 пикселями
    for row in rows_with_writing:
        if (row - row_end) > 5:
            lines.append((row_start, row_end))
            row_start = row
        row_end = row
    lines.append((row_start, row_end))

    line_images = [] #создаём массив для непосредственно разделенных изображений строк

    for (y0, y1) in lines:
        line_images.append(image.crop((0, y0, image.width, y1))) #вырезаем строки по одной

    return line_images

def recognize_handwriting(image_path):
    line_images = find_lines(image_path) #режем изображение на отдельные строки
    if not line_images:
        return "Текст не найден"

    recognised_lines = [] #массив расшифрованных строк

    for line_image in line_images:
        mask = line_image.point(lambda p : 255 if p < 220 else 0) #делаем маску и инвертируем цвета, нужно для bbox

        # обрезаем строку так, чтобы в ней был только текст, и добавляем небольшие поля по краям
        bbox = mask.getbbox()
        if bbox is not None:
            line_image = line_image.crop(bbox)
            line_image = ImageOps.expand(line_image, border=20, fill=255)

        line_image = line_image.convert("RGB") #изображение в формат RGB, который требует трансформер

        #преобразование в тензоры PyTorch и загрузка в память устройства, на котором выполняются вычисления
        pixel_values = processor(images=line_image, return_tensors="pt").pixel_values.to(device)

        #распознавание текста и преобразование в токены, no_grad уменьшает нагрузку, поскольку нам не нужно обучение
        with torch.no_grad(): generated_ids = model.generate(pixel_values, max_new_tokens=64)

        #декодирование токенов в русский текст
        recognised_lines.append(processor.batch_decode(generated_ids, skip_special_tokens=True)[0])

    return "\n".join(recognised_lines)
