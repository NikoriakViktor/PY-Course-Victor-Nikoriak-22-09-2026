from abc import ABC, abstractmethod

__all__ = ["CsvExporter", "MarkdownExporter"]

class Exporter(ABC):



    def export(self, rows):
        if len(rows) == 0:
            raise ValueError("List is empty")
        new_rows = []
        new_rows.append(self._header(list(rows[0].keys())))
        for row in rows:
            new_rows.append(self._row(list(row.values())))

        return "\n".join(new_rows)

    @abstractmethod
    def _header(self, columns):
        pass

    @abstractmethod
    def _row(self, values):
        pass


def _join(cells, sep):
    return sep.join(str(cell) for cell in cells)


class CsvExporter(Exporter):
    def _header(self, columns):
        return _join(columns, ",")

    def _row(self, values):
        return _join(values, ",")


class MarkdownExporter(Exporter):
    def _header(self, columns):
        return self._row(columns) + "\n" + ("|---" * len(columns)) + "|"

    def _row(self, values):
        return "| " + _join(values, " | ") + " |"

class TsvExporter(Exporter):
    def _header(self, columns):
        return _join(columns,"\t")

    def _row(self, values):
        return _join(values,"\t")