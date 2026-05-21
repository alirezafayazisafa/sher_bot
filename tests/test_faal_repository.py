import tempfile
import unittest
from pathlib import Path

from src.database.faal_repository import FaalRepository


class FaalRepositoryTest(unittest.TestCase):
    def test_loads_faals_from_mysql_dump(self):
        sql = """
        INSERT INTO `faals` (`id`, `Poem`, `Interpretation`) VALUES
        (1, 'الا یا ایها الساقی\\r\\nکه عشق آسان نمود', 'تعبیر اول'),
        (2, 'صلاح کار کجا و من خراب کجا', 'تعبیر دوم');
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "faals.sql"
            path.write_text(sql, encoding="utf-8")

            repo = FaalRepository(str(path))

            self.assertEqual(repo.get_total_count(), 2)
            faal = repo.get_random_faal()
            self.assertIsNotNone(faal)
            self.assertIn(faal.id, {1, 2})
            if faal.id == 1:
                self.assertIn("\n", faal.poem_text)


if __name__ == "__main__":
    unittest.main()
