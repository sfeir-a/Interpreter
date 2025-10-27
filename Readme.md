Author: Andrew Sfeir

INTERPRETER PROJECT:

    Files being submitted:
        interpreter.py - parser, pretty printer, and executor
        .txt files - test files that act as programs and program inputs to test interpreter

    To run the program:
        python3 interpreter.py "program.txt" "program_input.txt"

    NOTE: Order matters - first txt file in command must be your Core program and second txt file will be that program input.






TOKENIZER PROJECT:

    Files being submitted and what they do:
        Readme.md - This file
        design.txt - Text file explaining the design of the program and testing implementation and known bugs.
        tokenizer.py - The entire tokenizer code. Converts Core code into a stream of tokens to be used by Parser.
        test_methods.py - Tests methods in tokenizer.py that are needed by the parser, as well as additional cases.
        test_file_1.txt - Text file used in input of tokenizer.py to test basic funcionality.
        test_file_2.txt - Text file used in input of tokenizer.py to test invalid token case.
        test_file_3.txt - Text file used in input of tokenizer.py to test "negative number" and multiple digit numbers.

    To run the program:

    use the following command to run tokenizer.py:
        python3 tokenizer.py "example_file".txt

    NOTE: Replace "example_file" with an actual text file of your choosing. The above test files are some example
    files I used when running my program.

    To run my test file:
        python3 -m unittest test_methods.py

    