from exporters import *
from exporters import TsvExporter

rows = [
    {"name": "Ramen", "price": 1.5, "amount": 290},
    {"name": "T-Shirt", "price": 130, "amount": 9},
]


mrk = MarkdownExporter()
csv = CsvExporter()

print(csv.export(rows))
print(mrk.export(rows))

# Я изначально думал что здесь будут доступны класы MarkdownExport и CsvExporter
# Потому что в файле exporters мы указали какие именно файлы импортировать
# join доступен в использовании только самим классам, ведь мы его не ипортировали

print(dir())

# ['CsvExporter', 'MarkdownExporter',

tsv = TsvExporter()

print(tsv.export(rows))

# Я добавил класс TsvExporter не нужно было ничего переписывать, все что нужно было это отдельное его экспортировать в файл main
# параметр __all__ действуйте только при экспортировании с *

# Exporter в main.py недоступен ведь мы его не импортировали