from app.fizzbuzz import fizzbuzz


def test_first_15():
    assert fizzbuzz(15) == [
        "1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz",
        "11", "Fizz", "13", "14", "FizzBuzz",
    ]


def test_empty():
    assert fizzbuzz(0) == []


def test_length():
    assert len(fizzbuzz(100)) == 100
