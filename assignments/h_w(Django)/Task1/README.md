AI log: розбиралася з помилкою відсутньої таблиці tracker_project, створенням тестового проєкту через Django shell,
виправленням імпорту TaskSearchForm, перевіркою роботи clean_title() та clean(), а також шукала HTML-елементи помилок 
у DevTools і перевіряла перенаправлення POST → GET у Network, також допомога з написання html шаблонів


## Перевірка валідації форми
перед натисканням кнопки Save очікую помилки:
- title: помилка, оскільки значення `ok` містить лише 2 символи, а мінімальна довжина 3
- due_date: помилка, тому що для завдання з пріоритетом `urgent` обов'язково потрібно вказати дату виконання

## Поле Title
```html
<input id="id_title" type="text" name="title" value="ok"
       maxlength="200" required aria-invalid="true"
       aria-describedby="id_title_error">
```

## Список помилок Title
```html
<ul id="id_title_error" class="errorlist">
    <li>Title must contain at least 3 characters.</li>
</ul>
```

## Зв'язок між полем та помилкою
Атрибут `aria-describedby` поля `title` містить значення `id_title_error`, 
яке збігається з `id` списку помилок

## Список помилок Due Date
```html
<ul id="id_due_date_error" class="errorlist">
    <li>Urgent tasks must have a due date.</li>
</ul>
```

## Network
Після створення завдання з коректними даними у вкладці Network отримано:

- POST - статус 302: сервер успішно прийняв дані та виконав перенаправлення
- GET - статус 200: сторінка зі списком завдань успішно завантажилася



# Task 2
Task 2 виконувала в тому самому проєкті TaskFlow, що й Task 1 продовжила роботу з уже наявною структурою
У цьому завданні додала форму створення проєкту, спільний шаблон для відображення полів форм і перевірку пошукових параметрів

## ProjectForm
`ProjectForm` створено на основі `ModelForm`, тому що ця форма працює з моделлю `Project` і використовується для створення нового проєкту
для `TaskSearchForm` використовується звичайний `Form`, оскільки це потрібна тільки для отримання та перевірки параметрів пошуку
У `TaskForm` не можна використовувати `fields = "__all__"`, тому що користувач не повинен самостійно заповнювати всі поля моделі

# Зарезервований slug - new
Очікуваний результат: This slug is reserved.

# Уже існуючий slug - billing
Очікуваний результат: Project with this Slug already exists.
Django автоматично перевіряє унікальність поля під час валідації ModelFor

# Некоректний статус - ?status=banana
Очікуваний результат: Select a valid choice. banana is not one of the available choices
поле status у TaskSearchForm файлу forms.py, яке використовує допустимі значення Task.Status.choices


AI log: розбиралася зі створенням ProjectForm, перевіркою зарезервованих та повторних slug, 
підключенням спільного HTML-шаблону для полів форм і перевіркою фільтрації завдань за назвою та статусом
Також отримувала допомогу з написанням HTML-шаблонів і перевіркою повідомлень про помилки
