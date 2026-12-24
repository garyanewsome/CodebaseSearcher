import unittest

from app import repo_manager


class RepoNameTest(unittest.TestCase):
    def test_dot_names_are_refused(self):
        for value in ("..", ".", "owner/..", "../x", "./."):
            with self.assertRaises(ValueError, msg=value):
                repo_manager.resolve_repo(value)

    def test_ordinary_names_still_resolve(self):
        self.assertEqual(repo_manager.resolve_repo("Naradi")[1], "Naradi")
        self.assertEqual(repo_manager.resolve_repo("someone/repo.js")[1], "someone__repo.js")


if __name__ == "__main__":
    unittest.main()
