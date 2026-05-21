import csv
import tempfile
import unittest
from pathlib import Path

from src.database.poem_repository import PoemRepository


class PoemRepositoryTest(unittest.TestCase):
    def test_loads_shereno_and_poems_csv_formats_together(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            shereno_path = tmp_path / "shereno.csv"
            poems_path = tmp_path / "poems.csv"
            train_path = tmp_path / "train.csv"

            with shereno_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["Poem", "Poet", "Title", "Book"])
                writer.writeheader()
                writer.writerow(
                    {
                        "Poem": "به نام خداوند جان و خرد",
                        "Poet": "فردوسی",
                        "Title": "شاهنامه",
                        "Book": "شاهنامه",
                    }
                )

            with poems_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["", "poet", "text", "file"])
                writer.writeheader()
                writer.writerow(
                    {
                        "": "1",
                        "poet": "جیحون یزدی",
                        "text": "ظل شه را چو زری سوی صفاهان شد رای\nچرخ گردید زمین سای",
                        "file": "unknown_12.txt",
                    }
                )

            with train_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["id", "poem", "poet", "cat", "text"])
                writer.writeheader()
                writer.writerow(
                    {
                        "id": "1119",
                        "poem": "رباعی شمارهٔ ۱",
                        "poet": "خیام",
                        "cat": "رباعیات",
                        "text": "برخیز بتا بیا ز بهر دل ما",
                    }
                )

            repo = PoemRepository([str(shereno_path), str(poems_path), str(train_path)])

            self.assertEqual(repo.get_total_count(), 3)
            self.assertEqual(repo.search_poems("فردوسی", limit=5)[0].poet, "فردوسی")
            poem = repo.search_poems("صفاهان", limit=5)[0]
            self.assertEqual(poem.poet, "جیحون یزدی")
            self.assertEqual(poem.book, "")
            self.assertNotIn("unknown", poem.format_display().lower())
            train_poem = repo.search_poems("خیام", limit=5)[0]
            self.assertEqual(train_poem.title, "رباعی شمارهٔ ۱")
            self.assertEqual(train_poem.book, "رباعیات")
            self.assertEqual(repo.search_poem_text("خیام", limit=5), [])
            self.assertEqual(repo.search_poets("خیام", limit=5), ["خیام"])
            self.assertEqual(repo.get_books_by_poet("خیام"), ["رباعیات"])
            self.assertEqual(repo.get_poems_by_poet_book("خیام", "رباعیات", limit=5)[0].title, "رباعی شمارهٔ ۱")


if __name__ == "__main__":
    unittest.main()
