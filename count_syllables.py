# |---------------------------------IMPORTS---------------------------------|

import sys
from string import punctuation
import json
from nltk.corpus import cmudict

# |---------------------------------FUNCTIONS---------------------------------|

with open('missing_words.json') as f:
    missing_words = json.load(f)

cmudict = cmudict.dict()

def count_syllables(words):
    words = words.replace('-', ' ')
    words = words.lower().split()

    num_sylls = 0

    for word in words:
        word = word.strip(punctuation)

        if word.endswith(" 's") or word.endswith(" ’s"):
            word = word[:-2]

        if word in missing_words:
            num_sylls += missing_words[word]
        else:
            for phonemes in cmudict[word][0]:
                if phonemes[-1].isdigit():
                    num_sylls += 1

    return num_sylls

def main():
    while True:
        print('Syllable Counter')
        word = input('Enter a word or phrase; else press ENTER to exit: ')

        if word == '':
            sys.exit()

        try:
            num_syllables = count_syllables(word)
            print(f'Number of syllables in {word} is: {num_syllables}\n')
        except KeyError:
            print('Word not found. Try again.\n', file= sys.stderr)

# |---------------------------------MAINLOOP---------------------------------|

if __name__ == '__main__':
    main()
    