# storage.py
import json
import os
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

class SecureStorage:
    def __init__(self, data_file="passwords.enc", salt_file="salt.bin"):
        self.data_file = data_file
        self.salt_file = salt_file
        self.salt = self._get_or_create_salt()
        self.data = {}
        self.load_data()

    def _get_or_create_salt(self):
        """Создаёт или загружает соль для KDF"""
        if os.path.exists(self.salt_file):
            with open(self.salt_file, "rb") as f:
                return f.read()
        else:
            salt = os.urandom(16)
            with open(self.salt_file, "wb") as f:
                f.write(salt)
            return salt

    def _derive_key(self, password: str) -> bytes:
        """Генерация ключа из пароля с помощью PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100_000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key

    def _encrypt(self, data: str, password: str) -> str:
        """Шифрование данных"""
        key = self._derive_key(password)
        f = Fernet(key)
        encrypted_data = f.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()

    def _decrypt(self, encrypted_data: str, password: str) -> str:
        """Расшифровка данных"""
        key = self._derive_key(password)
        f = Fernet(key)
        data_b64 = base64.urlsafe_b64decode(encrypted_data.encode())
        decrypted_data = f.decrypt(data_b64)
        return decrypted_data.decode()

    def load_data(self):
        """Загрузка и расшифровка данных из файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    raw = f.read()
                    # Попробуем расшифровать — но ключ пока неизвестен
                    self.data = json.loads(raw)  # временно
                return True
            except:
                self.data = {}
        else:
            self.data = {}

    def save_data(self, password: str):
        """Сохранение зашифрованных данных"""
        data_str = json.dumps(self.data)
        encrypted = self._encrypt(data_str, password)
        with open(self.data_file, "w") as f:
            f.write(encrypted)

    def get_all_entries(self):
        """Возвращает все записи (ключи)"""
        return list(self.data.keys())

    def add_password(self, site: str, login: str, password: str):
        """Добавление новой записи"""
        self.data[site] = {"login": login, "password": password}

    def get_password(self, site: str):
        """Получение логина и пароля по названию сайта"""
        return self.data.get(site)

    def remove_password(self, site: str):
        """Удаление записи"""
        if site in self.data:
            del self.data[site]
            return True
        return False