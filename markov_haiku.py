# |---------------------------------PSEUDOCODE---------------------------------|
'''
> Import count_syllables module
> Load a training-corpus text file
> Process the training corpus for spaces, newline breaks, etc
> Map each word in corpus to the word after (Markov model order 1)
> Map each word pair in corpus to the word after (Markov model order 2)
> Give user choice of generating full haiku, redoing lines 2 or 3, or exiting
> If first line:
    ->> Target syllables = 5
    ->> Get random word from corpus <= 4 syllables (no 1-word lines)
    ->> Add word to line
    ->> Set random word = prefix variable
    ->> Get mapped words after prefix
    ->> If mapped words have too many syllables:
        ->>> Choose new prefix word at random & repeat
    ->> Choose new word at random from mapped words
    ->> Add new word to the line
    ->> Count syllables in word and calculate total in line
    ->> If syllables in line equal target syllables:
        ->>> Return line and last word pair in line
> Else if second or third line:
    ->> Target = 7 or 5
    ->> Line equals last word pair in previous line
    ->> While syllable target not reached:
        ->>> Prefix = last word pair in line
        ->>> Get mapped words after word-pair prefix
        ->>> If mapped words have too many syllables:
            ->>>> Choose new word-pair prefix at random and repeat
        ->>> Choose new word at random from mapped words
        ->>> Add new word to the line
        ->>> Count syllables in word and calculate total in line
        ->>> If total is great than target:
            ->>>> Discard word, reset total, and repeat
        ->>> Else if total is less than target:
            ->>>> Add word to line, keep total, and repeat
        ->>> Else if total is equal to target:
            ->>>> Add word to line
    ->> Return line and last word pair in line
> Display results and choice menu
'''
# |---------------------------------IMPORTS---------------------------------|

import sys
import logging
import random
from collections import defaultdict
from count_syllables import count_syllables

logging.disable(logging.CRITICAL)
logging.basicConfig(level= logging.DEBUG, format= '%(message)s')

# |---------------------------------FUNCTIONS---------------------------------|

def load_training_file(file):
    with open(file) as f:
        raw_haiku = f.read()
        return raw_haiku
    
def prep_training(raw_haiku):
    corpus = raw_haiku.replace('\n', ' ').split()
    return corpus

def map_word_to_word(corpus):
    limit = len(corpus) - 1
    dict1_to_1 = defaultdict(list)

    for index, word in enumerate(corpus):
        if index < limit:
            suffix = corpus[index + 1]
            dict1_to_1[word].append(suffix)
    
    logging.debug('map_word_to_word results for "sake" = %s\n', dict1_to_1['sake'])

    return dict1_to_1

def map_2_words_to_word(corpus):
    limit = len(corpus) - 2
    dict2_to_1 = defaultdict(list)

    for index, word in enumerate(corpus):
        if index < limit:
            key = word + ' ' + corpus[index + 1]
            suffix = corpus[index + 2]
            dict2_to_1[key].append(suffix)

    logging.debug('map_word_to_word results for "sake jug" = %s\n', dict2_to_1['sake jug'])

    return dict2_to_1

def random_word(corpus):
    word = random.choice(corpus)
    num_syls = count_syllables(word)

    if num_syls > 4:
        random_word(corpus)
    else:
        logging.debug('random word & syllables = %s %s\n', word, num_syls)
        return (word, num_syls)

def word_after_single(prefix, suffix_map_1, current_syls, target_syls):
    accepted_words = []
    suffixes = suffix_map_1.get(prefix)

    if suffixes != None:
        for candidate in suffixes:
            num_syls = count_syllables(candidate)

            if current_syls + num_syls <= target_syls:
                accepted_words.append(candidate)

    logging.debug('accepted words after "%s" = %s\n', prefix, set(accepted_words))

    return accepted_words

def word_after_double(prefix, suffix_map_2, current_syls, target_syls):
    accepted_words = []
    suffixes = suffix_map_2.get(prefix)

    if suffixes != None:
        for candidate in suffixes:
            num_syls = count_syllables(candidate)

            if current_syls + num_syls <= target_syls:
                accepted_words.append(candidate)

    logging.debug('accepted words after "%s" = %s\n', prefix, set(accepted_words))

    return accepted_words

def haiku_line(suffix_map_1, suffix_map_2, corpus,end_prev_line, target_syls):
    line = '2/3'
    line_syls = 0
    current_line = []

    if len(end_prev_line) == 0:
        line = '1'
        word, num_syls = random_word(corpus)

        current_line.append(word)
        line_syls += num_syls
        word_choices = word_after_single(word, suffix_map_1, line_syls, target_syls)

        while len(word_choices) == 0:
            prefix = random.choice(corpus)
            logging.debug('new random prefix = %s', prefix)

            word_choices = word_after_single(prefix, suffix_map_1, line_syls, target_syls)

        word = random.choice(word_choices)
        num_syls = count_syllables(word)
        logging.debug('word & syllables = %s %s', word, num_syls)

        line_syls += num_syls
        current_line.append(word)

        if line_syls == target_syls:
            end_prev_line.extend(current_line[-2:])
            return current_line, end_prev_line
    else:
        current_line.extend(end_prev_line)

    while True:
        logging.debug('line = %s\n', line)
        prefix = current_line[-2] + ' ' + current_line[-1]
        word_choices = word_after_double(prefix, suffix_map_2, line_syls, target_syls)

        while len(word_choices) == 0:
            index = random.randint(0, len(corpus) - 2)
            prefix = corpus[index] + ' ' + corpus[index + 1]
            logging.debug('new random prefix = %s', prefix)
            word_choices = word_after_double(prefix, suffix_map_2, line_syls, target_syls)
            
        word = random.choice(word_choices)
        num_syls = count_syllables(word)
        logging.debug('word & syllables = %s %s', word, num_syls)

        if line_syls + num_syls > target_syls:
            continue
        elif line_syls + num_syls < target_syls:
            current_line.append(word)
            line_syls += num_syls
        elif line_syls + num_syls == target_syls:
            current_line.append(word)
            break
            
    end_prev_line = []
    end_prev_line.extend(current_line[-2:])

    if line == '1':
        final_line = current_line[:]
    else:
        final_line = current_line[2:]
            
    return final_line, end_prev_line

def main():
    intro = '\nA thousand monkeys at a thousand typewriters...or one computer...can sometimes produce a haiku.\n'
    print(f'{intro}')

    raw_haiku = load_training_file('train.txt')
    corpus = prep_training(raw_haiku)
    suffix_map_1 = map_word_to_word(corpus)
    suffix_map_2 = map_2_words_to_word(corpus)
    final = []

    choice = None

    while choice != '0':

        print(
            '''
            Japanese Haiku Generator

            0 - Quit
            1 - Generate a Haiku
            2 - Regenerate Line 2
            3 - Regenerate Line 3
            '''
            )
        
        choice = input('Choice: ')
        print()

        if choice == '0':
            print('Sayonara!')
            sys.exit()

        elif choice == '1':
            final = []
            end_prev_line = []
            first_line, end_prev_line1 = haiku_line(suffix_map_1, suffix_map_2, corpus, end_prev_line, 5)

            final.append(first_line)
            line, end_prev_line2 = haiku_line(suffix_map_1, suffix_map_2, corpus, end_prev_line1, 7)

            final.append(line)
            line, end_prev_line3 = haiku_line(suffix_map_1, suffix_map_2, corpus, end_prev_line2, 5)

            final.append(line)

        elif choice == '2':
            if not final:
                print('Please generate a full haiku first (Option 1).')
                continue
            else:
                line, end_prev_line2 = haiku_line(suffix_map_1, suffix_map_2, corpus, end_prev_line1, 7)

                final[1] = line
        
        elif choice == '3':
            if not final:
                print('Please generate a full haiku first (Option 1).')
                continue
            else:
                line, end_prev_line3 = haiku_line(suffix_map_1, suffix_map_2, corpus, end_prev_line2, 5)

                final[2] = line
            
        else:
            print('Invalid choice.', file= sys.stderr)
            continue

        print()
        print(' '.join(final[0]), file= sys.stderr)
        print(' '.join(final[1]), file= sys.stderr)
        print(' '.join(final[2]), file= sys.stderr)
        print()

    input('\n\nPress the ENTER key to exit.')

# |---------------------------------MAINLOOP---------------------------------|

if __name__ == '__main__':
    main()
    