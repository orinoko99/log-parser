# log_parser.py
# Парсер и анализатор логов
# читает текст логов (как строку)
# извлекает из них данные через регулярные выражения
# структурирует их в словари и списки
# даёт аналитику

import re

# текст лога
log_raw = """
[2026-03-17 09:58:12] INFO User: Ivan Action: login
[2026-03-17 09:59:01] INFO User: Anna Action: login
[2026-03-17 10:00:45] WARNING User: Ivan Action: retry_payment
[2026-03-17 10:01:03] ERROR User: Anna Action: payment_failed
[2026-03-17 10:02:17] INFO User: Ivan Action: view_page
[2026-03-17 10:03:22] INFO User: Sergey Action: login
[2026-03-17 10:04:10] ERROR User: Ivan Action: payment_failed
[2026-03-17 10:05:33] INFO User: Anna Action: logout

[2026-03-17 10:06:01] INFO User: Ivan Action: login
[2026-03-17 10:06:45] WARNING User: Ivan Action: retry_payment
[2026-03-17 10:07:12] ERROR User: Ivan Action: payment_failed
[2026-03-17 10:08:55] INFO User: Sergey Action: view_page

INVALID LINE WITHOUT FORMAT

[2026-03-17 10:09:33] INFO User: Anna Action: view_page
[2026-03-17 10:10:21] ERROR User: Sergey Action: payment_failed
[2026-03-17 10:11:00] INFO User: Ivan Action: logout

[2021/03/17 10:11:45] INFO User: Ivan Action: login   ← неправильный формат даты

[2022-03-17 10:12:30] INFO User Ivan Action: login   ← нет двоеточия после User
[2022-03-17 10:13:05] WARNING User: Anna Action retry_payment   ← нет двоеточия после Action

[2026-03-17 10:14:22] INFO User: Ivan Action: view_page
[2026-03-17 10:15:01] ERROR User: Anna Action: payment_failed
[2026-03-17 10:16:44] INFO User: Sergey Action: logout

RANDOM TEXT 123 ###

[2026-03-17 10:17:33] INFO User: Ivan Action: login
[2026-03-17 10:18:59] WARNING User: Sergey Action: retry_payment
[2026-03-17 10:19:41] ERROR User: Sergey Action: payment_failed

[2026-03-17 10:20:00] INFO User: Anna Action: login
[2026-03-17 10:21:15] INFO User: Ivan Action: view_page
[2026-03-17 10:22:27] ERROR User: Ivan Action: payment_failed

[2026-03-17 10:23:55] INFO User: Sergey Action: login
[2026-03-17 10:24:31] INFO User: Anna Action: logout
[2026-03-17 10:25:02] WARNING User: Anna Action: retry_payment

[2026-03-17 10:26:18] INFO User: Ivan Action: logout

BROKEN [2026-03-17 10:27:00 INFO User: Ivan Action: login

[2026-03-17 10:28:45] ERROR User: Anna Action: payment_failed
[2026-03-17 10:29:59] INFO User: Sergey Action: view_page
"""

# разбивает текст на строки
# с помощью re вытаскивает:
# дату, время, уровень (INFO, ERROR, WARNING), пользователя, действие
# возвращает список словарей, список ошибок в парсинге лога
def parse_logs(log_text):
    result = [] # список словарей
    errors = [] # ошибки в парсинге лога
   
    # разбиваем текст на строки
    log_strings = log_text.split('\n')

    # парсим дату, время, уровень (INFO, ERROR, WARNING), пользователя, действие
    # регулярное выражение для разбивки строки по группам
    reg = re.compile(r'''^\[(?P<Year>\d{4})\-(?P<Month>\d{2})\-(?P<Day>\d{2})\s # дата
                            (?P<Hour>\d{2}):(?P<Min>\d{2}):(?P<Sec>\d{2})\]\s   # время
                              (?P<Level>(INFO|ERROR|WARNING))\sUser:\s         # уровень
                              (?P<User>[A-Za-z0-9_-]+)\s                       # пользователь
                              Action:\s(?P<Action>[A-Za-z0-9_-]+)$             # действие
                              ''', re.VERBOSE)

   # перебираем строки и парсим их
    for s in log_strings:
        r = reg.fullmatch(s)
        if r: 
            # print(res.groups())
            result.append({
                'date':f'{r.group('Year')}-{r.group('Month')}-{r.group('Day')}',
                'time':f'{r.group('Hour')}:{r.group('Min')}:{r.group('Sec')}',
                'level':f'{r.group('Level')}',
                'user':f'{r.group('User')}',
                'action':f'{r.group('Action')}'
            })
        else:
            if s:
                errors.append(f'Ошибка в строке лога. Некорректный формат строки: {s}')
    return result, errors

# получает список словарей
# считает и возвращает словарь содержащий имя пользователя и количество ошибок
def count_errors(logs):
    if not logs:  # проверка на корректность параметра
        print('count_errors(): аргумент logs должен содержать значения')
        return

    errors = {} # возвращаемый список ошибок

    for l in logs:
        if l['level'] == 'ERROR':
            if l['user'] not in errors:
                errors.setdefault(l['user'], 1)
            else:
                errors[l['user']] = errors[l['user']] + 1

    return errors

# получает список словарей
# возвращает самое популярное действие
def most_popular_action(logs):
    if not logs:  # проверка на корректность параметра
        print('count_errors(): аргумент logs должен содержать значения')
        return

    most_popular = {}

    for i in logs:
        if i['action'] not in most_popular:
            most_popular.setdefault(i['action'], 1)
        else:
            most_popular[i['action']] = most_popular[i['action']] + 1

    max_key = max(most_popular, key = lambda key: most_popular[key])
    return [max_key, most_popular[max_key]]

# выводлит и обрабатывает меню пользователя
def menu():
    menutext = '''
        1 — Показать все логи
        2 — Наиболее популярное действие
        3 — Только ошибки
        4 — Найти по пользователю / по level / по action        
    '''

    result = {'menu_num': None, 'user': None, 'action': None, 'level': None}

    # цикл, который продолжается, пока пользователь не введет корректное значение меню
    while True:
        try:
            user_option = int(input(menutext))
            if user_option > 0 and user_option <= 4:
                break
            else:
                print('Введите число соответствующее пункту меню ')
        except ValueError:
            print('Введите число соответствующее пункту меню ')
    
    result['menu_num'] = user_option

    if user_option == 4:    # Найти по пользователю, level, action
        result['user'] = input('Введите имя пользователя, или Enter (для выбора всех пользователей): ')
        result['action'] = input('Введите назначние action, Enter - без выбора action: ')
        result['level'] = input('Введите level, Enter - без выбора level: ')

    return result

# вывод логов в удобочитаемом формате
def print_log(logs, type_log = None):
    if type_log == 2:           # Наиболее популярное действие
        print(f'Наиболее популярное действие: {logs[0]}, встречается {logs[1]} раз')
    elif type_log == 3:         # Только ошибки
        print(f'Количество ошибок пользователя: ')
        for k,v in logs.items():
            print(f'{k}:{v}')
    else:
        for l in logs:          # все логи или отфильтрованные
            print(f'date: {l['date']}, time: {l['time']}, level: {l['level']}, \
user: {l['user']}, action: {l['action']}')
    
# Фильтр логов
# функция возвращает список логов
# для пользователя user (если user = None, то для всех):
# level - [ERROR, INFO, WARNING, None], 
# action = любое действие или None
def filter_logs(logs, user = None, level = None, action = None):
    if not logs:  # проверка на корректность параметра
        print('filter_logs(): аргумент logs должен содержать значения')
        return
    
    result = []    # возвращаемый список с отфильтрованым логом

    for r in logs:
        isUser = user.lower() == r['user'].lower() if user else True            # если user = None - то не фильтруем пользователей
        isLevel = level.lower() == r['level'].lower() if level else True        # если level = None - то не фильтруем level
        isAction = action.lower() == r['action'].lower() if action else True    # если action = None - то не фильтруем action
        if isUser and isLevel and isAction:
            result.append(r)

    return result

def main():
    if not log_raw:
        print('main(): лог не должен быть пустым')
        return

    parsed_log, errors = parse_logs(log_raw)    # парсим логи в словарь
    
    if len(errors) > 0:
        print('в процессе парсинга возникли ошибки: ')
        print('\n'.join(errors))
    
    choice = menu()

    if choice['menu_num'] == 1:         # Показать все логи
        print_log(filter_logs(parsed_log))
    if choice['menu_num'] == 2:         # Наиболее популярное действие
        print_log(most_popular_action(parsed_log), 2)
    if choice['menu_num'] == 3:         # Только ошибки
        print_log(count_errors(parsed_log), 3)
    if choice['menu_num'] == 4:         # Найти по пользователю / по level / по action
        print_log(filter_logs(parsed_log, user = choice['user'], level = choice['level'], action = choice['action']))

if __name__ == "__main__":
    main()