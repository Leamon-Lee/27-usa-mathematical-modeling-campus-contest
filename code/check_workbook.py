"""Read-only comparison of a supplied result.xlsx with the computed answer cells."""

from sys import argv

from openpyxl.utils.cell import range_boundaries
from solve import OUT, ROOT, SRC, json, load_workbook


def verify(path):
    template = load_workbook(SRC / "Results_Template.xlsx")
    output = load_workbook(path)
    assert (
        output.sheetnames
        == template.sheetnames
        == ["Problem_1", "Problem_2", "Problem_3"]
    )
    values = json.loads((OUT / "answers.json").read_text())
    for src, dst, blocks in zip(template, output, values):
        expected = {}
        for addr, rows in blocks.items():
            col, row, last_col, last_row = range_boundaries(addr)
            assert len(rows) == last_row - row + 1
            for i, entries in enumerate(rows):
                assert len(entries) == last_col - col + 1
                for j, value in enumerate(entries):
                    expected[row + i, col + j] = value
        assert dst.max_row == src.max_row and dst.max_column == src.max_column
        for cells in src:
            for cell in cells:
                pos = (cell.row, cell.column)
                target = dst[cell.coordinate]
                answer = expected.get(pos, cell.value)
                if pos in expected:
                    assert cell.value is None
                    if isinstance(answer, float):
                        answer = round(answer, 6)
                        if cell.column != 2 or dst.title == "Problem_1" or cell.row > 8:
                            assert target.number_format == "0.000000"
                assert target.value == answer, (
                    src.title,
                    cell.coordinate,
                    answer,
                    target.value,
                )
        print(dst.title, len(expected), "answers checked; all other values preserved")


if __name__ == "__main__":
    verify(argv[1] if len(argv) > 1 else ROOT / "submission" / "result.xlsx")
