from pygame import mixer as p_mixer
from src.globals import ASSET_DIR


class SoundCache:
    cache = dict()

    @classmethod
    def get_sound(cls, file_name: str) -> p_mixer.Sound:
        """Загружает звук. Кэширует запросы.

        Работает только с .wav файлами. Если указано название фала с другим расширением поведение не определено.
        file_name указывает файл, из которого загружается текстура. В file_name должно быть название
        файла без расширения.

        """
        if cls.cache.get(file_name) is None:
            cls.cache[file_name] = p_mixer.Sound(ASSET_DIR + file_name + ".wav")
        return cls.cache[file_name]
