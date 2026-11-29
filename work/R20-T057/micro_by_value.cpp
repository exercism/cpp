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

// The contrast: the sentence is taken by value, so every call copies it.
bool found_letter(char a, Sentence s) {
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
    std::cout << "by value: " << Sentence::copies << " copies\n";
}