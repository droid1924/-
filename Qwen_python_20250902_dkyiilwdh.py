# main.py
import getpass
from storage import SecureStorage

def clear_screen():
    print("\n" + "-"*50 + "\n")

def main():
    storage = SecureStorage()

    print("🔐 Добро пожаловать в Менеджер паролей!")

    # Ввод мастер-пароля
    master_password = getpass.getpass("Введите мастер-пароль: ")

    # Попробуем расшифровать данные
    try:
        with open("passwords.enc", "r") as f:
            encrypted_data = f.read()
        # Проверим, можно ли расшифровать — временно
        temp_storage = SecureStorage()
        temp_storage.data = json.loads(temp_storage._decrypt(encrypted_data, master_password))
        print("✅ Доступ разрешён.")
    except Exception:
        print("⚠️  Не удалось расшифровать данные.")
        choice = input("Создать новое хранилище? (y/n): ")
        if choice.lower() != 'y':
            return
        else:
            storage.data = {}

    while True:
        clear_screen()
        print("🔐 Менеджер паролей")
        print("1. Добавить пароль")
        print("2. Показать пароль")
        print("3. Удалить пароль")
        print("4. Показать все сервисы")
        print("5. Сохранить и выйти")

        choice = input("\nВыберите действие: ")

        if choice == "1":
            site = input("Название сервиса (например, Gmail): ")
            login = input(f"Логин для {site}: ")
            password = getpass.getpass(f"Пароль для {site}: ")
            storage.add_password(site, login, password)
            print("✅ Пароль добавлен (в памяти).")

        elif choice == "2":
            site = input("Название сервиса: ")
            entry = storage.get_password(site)
            if entry:
                print(f"\n🔐 {site}")
                print(f"Логин: {entry['login']}")
                print(f"Пароль: {entry['password']}")
            else:
                print("❌ Запись не найдена.")

        elif choice == "3":
            site = input("Название сервиса для удаления: ")
            if storage.remove_password(site):
                print("✅ Запись удалена.")
            else:
                print("❌ Не найдено.")

        elif choice == "4":
            entries = storage.get_all_entries()
            if entries:
                print("\n📋 Ваши сервисы:")
                for site in entries:
                    print(f"  • {site}")
            else:
                print("📦 Нет сохранённых паролей.")

        elif choice == "5":
            storage.save_data(master_password)
            print("💾 Данные сохранены. До свидания!")
            break

        else:
            print("❌ Неверный выбор. Попробуйте снова.")

if __name__ == "__main__":
    main()