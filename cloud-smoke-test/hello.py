"""Public, synthetic cloud smoke test. No secrets or personal data."""

def add(a, b):
    return a + b

if __name__ == "__main__":
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
    print("PASS: arithmetic smoke tests")
