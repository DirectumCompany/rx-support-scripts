# coding: utf-8
import os
import sys
import logging
import argparse

# Настройка логирования для вывода в консоль
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def load_fonttools():
    """Настраивает путь к библиотеке fontTools (в zip или папке рядом)."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Добавить путь к архиву с библиотекой, если он лежит рядом со скриптом
    zip_path = os.path.join(script_dir, "fontTools.zip")
    if os.path.exists(zip_path):
        if zip_path not in sys.path:
            sys.path.insert(0, zip_path)
            return

    # Добавить путь к папке со скриптом, чтобы найти распакованную библиотеку рядом
    # (Python ищет модули в текущей директории запуска, но она может отличаться от папки скрипта)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
        
    # Проверка наличия модуля после настройки путей
    try:
        import fontTools
    except ImportError:
        raise ImportError("Library 'fontTools' not found in script directory (fontTools.zip or folder).")

def split_ttc(ttc_path, output_dir=None):
    """
    Разделяет файл коллекции шрифтов (.ttc) на отдельные файлы (.ttf).
    """
    
    try:
        # Подключить библиотеку из локальных источников
        load_fonttools()
        from fontTools.ttLib import TTCollection
    except ImportError as e:
        logger.error(f"Error: {e}")
        logger.error("Please place 'fontTools.zip' (containing the library) or the 'fontTools' folder next to this script.")
        logger.error("Alternatively, install it globally via pip: 'pip install fonttools'")
        sys.exit(1)

    # Проверить существование входного файла
    if not os.path.exists(ttc_path):
        logger.error(f"File not found: {ttc_path}")
        return

    # Определить папку для сохранения результатов (по умолчанию - рядом с исходным файлом)
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(ttc_path))
    
    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
        except OSError as e:
            logger.error(f"Error creating output directory: {e}")
            return

    logger.info(f"Processing {ttc_path}...")
    
    try:
        collection = TTCollection(ttc_path)
        for i, font in enumerate(collection.fonts):
            # Получить PostScript-имя шрифта из таблицы имен (ID 6) для названия файла
            font_name = None
            # font['name'] - таблица имен, ищем запись с ID 6
            for record in font['name'].names:
                if record.nameID == 6:
                    font_name = record.toUnicode()
                    break
            
            if not font_name:
                font_name = f"font_{i}"
            
            # Очистить имя файла от недопустимых символов
            safe_name = "".join(x for x in font_name if x.isalnum() or x in ('-', '_'))
            file_name = f"{safe_name}.ttf"
            out_file = os.path.join(output_dir, file_name)
            
            logger.info(f"Saving {file_name}...")
            font.save(out_file)
            
        logger.info("Done.")

    except Exception as e:
        logger.error(f"Error splitting TTC file: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split TTC font collection into separate TTF files.")
    parser.add_argument("path", help="Path to the .ttc file")
    parser.add_argument("--output", "-o", help="Output directory (optional, default is source file directory)", default=None)
    
    args = parser.parse_args()
    
    split_ttc(args.path, args.output)
