# Hints

## Passing the sentence: `const` reference

The reference solution's helper takes the sentence like this:

```cpp
bool found_letter(char a, const std::string &s)
```

`const std::string &s` is a reference to const: the function gets a read-only view of the caller's string instead of its own copy. A `char` is tiny, so it is passed by value. A whole sentence can be long, so it is passed by `const` reference.

This matters here because `is_pangram` asks `found_letter` about each of the 26 letters, so the sentence is passed 26 times.

The program below counts copies with a small wrapper type, so you can see them (it does not solve the exercise):

```cpp
#include <iostream>
#include <string>
#include <utility>

// A tiny wrapper that counts how many times it is copied.
struct Sentence {
    std::string text;
    static int copies;

    explicit Sentence(std::string t) : text(std::move(t)) {}
    Sentence(const Sentence &other) : text(other.text) { ++copies; }
};

int Sentence::copies = 0;

// Same shape as the reference helper: a char by value, the sentence by const reference.
bool found_letter(char a, const Sentence &s) {
    for (char c : s.text) {
        if (c == a) {
            return true;
        }
    }
    return false;
}

int main() {
    Sentence sentence{"The quick brown fox jumps over the lazy dog"};
    for (char letter = 'a'; letter <= 'z'; ++letter) {
        found_letter(letter, sentence);
    }
    std::cout << "const reference: " << Sentence::copies << " copies\n";
}
```

Expected output:

```text
const reference: 0 copies
```

Now remove the `const` and the `&`, so the parameter becomes `Sentence s`, and change the output label to `by value: `. Every call now copies the whole sentence:

```text
by value: 26 copies
```

The answers from `found_letter` are identical, but there are 26 copies instead of none. As a rule of thumb, pass cheap types like `char` by value, and pass things you only read but that are expensive to copy, like strings, by `const` reference.

Further reading: [Reference declaration](https://en.cppreference.com/w/cpp/language/reference) on cppreference.