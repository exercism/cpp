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