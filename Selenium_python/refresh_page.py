#Импорт модуля time для работы с задержками
import time
# Импорт необходимых модулей Selenium для работы с Chrome
from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.webdriver.chrome.service import Service as ChromeService
# Импорт webdriver-manager для автоматической установки драйвера Chrome последней версии
from webdriver_manager.chrome import ChromeDriverManager
#Импорт констант с данными конфигурационных файлов, локаторов, параметров тестов
from constants_data import CONFIG, LOCATORS, TEST_CASES


def get_options(): # Опции драйвера с отключенными разрешениями и уведомлениями
    options = webdriver.ChromeOptions()
    # Не открывать браузер (режим headless)
    options.add_argument("--headless")
    return options


def open_browser(driver): #Открытие сайта указанным браузером
    # Переход на указанную страницу в браузере
    driver.get(CONFIG.get('base_url'))
    # Установка размера окна браузера в разрешение 1920x1080 (FHD)
    driver.set_window_size(*CONFIG.get('window_size'))
    print("Сайт открыт")


def try_to_authorization(test_case, driver):
    # Заполнение поля логина
    fill_in_the_fields(
        driver,
        LOCATORS.get('login_page')['username'],
        test_case.get('login')
    )
    # Заполнение поля пароля
    fill_in_the_fields(
        driver,
        LOCATORS.get('login_page')['password'],
        test_case.get('password')
    )
    # Нажатие на кнопку Login
    click_login_button(
        driver,
        LOCATORS.get('login_page')['login_button']
    )
    # Проверка на появленние корректного сообщения об ошибке
    check_error_message(
        driver,
        LOCATORS.get('login_page')['error_text'],
        test_case.get('expected_error'),
        test_case.get('name')
    )
    # Проверка на возможность закрытия сообщения об ошибке
    try_to_close_error_button(
        driver,
        LOCATORS.get('login_page')['error_close_button'],
        LOCATORS.get('login_page')['error_text'],
        test_case.get('name')
    )


def fill_in_the_fields(driver, locator, field_value):
    # Установка значения в поле по локатору
    field = driver.find_element(*locator[0])
    # Ввод значений в поле
    field.send_keys(field_value)
    # Вывод сообщения в консоль
    print(f"Поле \"{locator[1]}\" заполнено, данными: {field.get_attribute('value')}")
    time.sleep(1) # Задержка перед выполнением следующей команды


def click_login_button(driver, locator): # Нажатие кнопки Login
    # Нажатие на кнопку по локатору
    driver.find_element(*locator[0]).click()
    # Вывод сообщения в консоль
    print(f"Кнопка \"{locator[1]}\" нажата")
    time.sleep(1) # Задержка перед выполнением следующей команды


def check_error_message(driver, locator, expected_message, test_name):
    # Получение сообщения об ошибке
    current_message = get_error_message(driver, locator)
    # Проверка корректности полученной ошибки
    assert current_message == expected_message, \
        (f"Тест {test_name}! Некорректное сообщение об ошибке"
         f"\nполучено:{current_message}, ожидалось:{expected_message}")
    # Вывод сообщения в консоль
    print(f"Тест \"{test_name}\" на проверку корректности сообщения пройден")


def try_to_close_error_button(driver, locator_button, locator_message, test_name):
    # Нажатие на кнопку закрытия сообщения об ошибке
    driver.find_element(*locator_button[0]).click()
    # Вывод сообщения в консоль
    print("Кнопка закрытия сообщения об ошибке нажата")
    # Задержка
    time.sleep(1)
    # Проверка отсутсвия сообщения об ошибки после закрытия окна
    assert get_error_message(driver, locator_message) is None,\
        f"Тест {test_name}! Сообщения об ошибке не должно быть"
    # Вывод сообщения в консоль
    print(f"Тест \"{test_name}\" на проверку закрытия сообщения об ошибке пройден")


def get_error_message(driver, locator):
    # Попытка получения сообщения об ошибке
    try:
        return driver.find_element(*locator[0]).text
    except NoSuchElementException:
        return None


def main(): # Основная программа
    # Получение web драйвера браузера Chrome
    driver = webdriver.Chrome(
        options=get_options(),
        service=ChromeService(ChromeDriverManager().install())
    )
    open_browser(driver)  # Открытие сайта

    for test_case in TEST_CASES:
        #Запуск теста из пула тест-кейсов
        try_to_authorization(test_case, driver)
        # Вывод сообщения в консоль
        print(f"\nТест {test_case.get('name')} пройден!\n")

        if test_case != TEST_CASES[-1]:
            print("Обновление страницы для следующего теста\n")
            driver.refresh()
            # Задержка перед выполнением следующего теста
            time.sleep(1)

    driver.quit() # Закрытие браузера
    print("Сайт закрыт")  # Вывод сообщения в консоль


if __name__ == '__main__':
    main()