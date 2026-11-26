import webbrowser
from pathlib import Path
import shutil
import subprocess
import winreg

try:
    import speech_recognition as sr
except ModuleNotFoundError as error:
    raise SystemExit(
        "Модуль speech_recognition не найден. Запустите скрипт через виртуальное "
        "окружение проекта: .\\venv\\Scripts\\python.exe chess.py"
    ) from error


CHESS_URL = "https://www.chess.com/"
TRIGGER_PHRASES = ("шахматы", "ша́хматы", "chess")
FIREFOX_URLS = (
    Path("C:/Program Files/Mozilla Firefox/firefox.exe"),
    Path("C:/Program Files (x86)/Mozilla Firefox/firefox.exe"),
    Path.home() / "AppData" / "Local" / "Mozilla Firefox" / "firefox.exe",
)


def text_contains_trigger(text: str) -> bool:
    normalized = text.lower().replace("ё", "е")
    return any(phrase in normalized for phrase in TRIGGER_PHRASES)


def open_chess_in_firefox() -> None:
    firefox_path = find_firefox()

    if firefox_path:
        subprocess.Popen([firefox_path, CHESS_URL])
        return

    raise SystemExit(
        "Mozilla Firefox не найден. Укажите программу Firefox или установите её."
    )


def find_firefox() -> str | None:
    firefox_command = shutil.which("firefox")
    if firefox_command:
        return firefox_command

    for path in FIREFOX_URLS:
        if path.is_file():
            return str(path)

    registry_roots = (
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Mozilla\Mozilla Firefox"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Mozilla\Mozilla Firefox"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Mozilla\Mozilla Firefox"),
    )

    for root, key_path in registry_roots:
        try:
            with winreg.OpenKey(root, key_path) as key:
                version, _ = winreg.QueryValueEx(key, "CurrentVersion")
                main, _ = winreg.OpenKey(key, rf"{version}\Main")
                executable, _ = winreg.QueryValueEx(main, "PathToExe")
                if Path(executable).is_file():
                    return executable
        except OSError:
            continue

    return None


def find_microphone() -> int | None:
    preferred_names = (
        "Fifine Microphone",
        "3- Fifine Microphone",
    )

    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        if name in preferred_names or "fifine" in name.lower():
            return index

    return None


def main() -> None:
    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True
    recognizer.energy_threshold = 300
    recognizer.pause_threshold = 0.8

    try:
        microphone_index = find_microphone()
        microphone = sr.Microphone(device_index=microphone_index)
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print(f"Порог микрофона: {recognizer.energy_threshold:.0f}")
        print(
            "Микрофон: "
            + (
                sr.Microphone.list_microphone_names()[microphone_index]
                if microphone_index is not None
                else "микрофон Windows по умолчанию"
            )
        )
    except (OSError, AttributeError) as error:
        raise SystemExit(f"Не удалось открыть микрофон: {error}") from error

    print("Говорите «шахматы». Для выхода нажмите Ctrl+C.")

    try:
        while True:
            try:
                with microphone as source:
                    audio = recognizer.listen(source, phrase_time_limit=5)

                text = recognizer.recognize_google(
                    audio,
                    language="ru-RU",
                ).lower()
                print(f"Распознано: {text}")

                if text_contains_trigger(text):
                    print("Открываю chess.com...")
                    open_chess_in_firefox()
                    break
            except sr.UnknownValueError:
                print("Речь не распознана. Говорите ближе к микрофону и громче.")
            except sr.RequestError as error:
                print(f"Ошибка распознавания речи: {error}")
    except KeyboardInterrupt:
        print("\nБот остановлен.")


if __name__ == "__main__":
    main()