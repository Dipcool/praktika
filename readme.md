# Судоку

Учебный проект по технологиям непрерывной разработки. Изменения в master проходят через GitHub pull request. Для слияния выбираем Create a merge commit, чтобы сохранить историю и авторов коммитов.

## Практика 1. Git

В начале репозиторий создан командой git init -b master. Ветка master отправлена на GitHub один раз, после чего включена защита от прямых обновлений.

### Часть 1

~~~sh
git switch -c codex/practice-1-start origin/master
git add src.cpp src.h
git commit -m "Добавить пробное поле судоку"
git add src1.cpp
git commit -m "Добавить проверку цифры судоку"
git push -u origin codex/practice-1-start
~~~

На GitHub слить PR в master отдельным коммитом.

~~~sh
git switch -c codex/practice-1-headers codex/practice-1-start~1
git rm src.cpp
git add src1.h
git commit -m "Заменить демонстрационный файл заголовком"
git add readme.md
git commit -m "Описать команды первой практики"
git push -u origin codex/practice-1-headers
~~~

На GitHub слить второй PR в master отдельным коммитом.

### Часть 2

Создать t11 и t12 от одного состояния master. Отправить обе ветки через отдельные PR после ребейза t12_1.

~~~sh
git fetch origin
git switch -c t11 origin/master
git add src3.cpp
git commit -m "Добавить проверку хода"

git switch -c t12 origin/master
git add src4.cpp
git commit -m "Добавить разбор введённой цифры"
git add src5.cpp
git commit -m "Добавить пример поля"

git switch -c t12_1 HEAD~1
git add src5.h
git commit -m "Добавить заголовок примера поля"
git rebase t12
git switch t12
git merge --ff-only t12_1

git push -u origin t11
git push -u origin t12
git push -u origin t12_1
~~~

На GitHub сначала слить PR из t11, потом PR из t12. После ребейза t12 и t12_1 указывают на один коммит, поэтому в master достаточно PR из t12. Итоговое состояние отмечено тегом practice-1.

~~~sh
git log --graph --oneline --decorate practice-1
~~~


## Практика 2. Игра

Судоку на Python с графическим интерфейсом Tkinter. Для запуска нужен Python 3.10 или новее с Tkinter.

~~~powershell
python app.py
~~~

Логика игры находится в sudoku.py, окно и клавиатурное управление — в app.py. Клетку можно выбрать мышью или стрелками. Для ввода используйте цифры 1–9, для очистки — Delete.
