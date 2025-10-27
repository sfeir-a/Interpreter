import unittest
import tempfile
import os
from tokenizer import CoreTokenizer  # Assuming the previous code is in tokenizer.py

class TestCoreTokenizer(unittest.TestCase):
    def setUp(self):
        """Create temporary files for testing."""
        self.temp_files = []
        self.tokenizers = []


    def tearDown(self):
        """Clean up temporary files after testing."""
        for tokenizer in self.tokenizers:
            tokenizer.close_file()
        for file_path in self.temp_files:
            try:
                os.remove(file_path)
            except:
                pass

    def create_temp_file(self, content):
        """Helper method to create a temporary file with given content."""
        temp = tempfile.NamedTemporaryFile(mode='w', delete=False)
        self.temp_files.append(temp.name)
        temp.write(content)
        temp.close()
        return temp.name
    
    def create_tokenizer(self, content):
        """Helper method to create a tokenizer with given content."""
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        self.tokenizers.append(tokenizer)
        return tokenizer

    def test_constructor(self):
        """Test if the constructor properly initializes the tokenizer."""
        filename = self.create_temp_file("program")
        tokenizer = CoreTokenizer(filename)
        self.assertEqual(tokenizer.getToken(), 1) 
        
    def test_reserved_words(self):
        """Test if all reserved words are properly tokenized."""
        content = "program begin end int if then else while loop read write"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        expected_tokens = range(1, 12)
        for expected in expected_tokens:
            self.assertEqual(tokenizer.getToken(), expected)
            tokenizer.skipToken()

    def test_special_symbols(self):
        """Test if all special symbols are properly tokenized."""
        content = "; , = ! [ ] && || ( ) + - * != == < > <= >="
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        expected_tokens = range(12, 31) 
        for expected in expected_tokens:
            self.assertEqual(tokenizer.getToken(), expected)
            tokenizer.skipToken()

    def test_integers(self):
        """Test if integers are properly tokenized."""
        content = "123 456 789"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        for expected in ["123", "456", "789"]:
            self.assertEqual(tokenizer.getToken(), CoreTokenizer.INTEGER)
            self.assertEqual(tokenizer.intVal(), int(expected))
            tokenizer.skipToken()

    def test_identifiers(self):
        """Test if identifiers are properly tokenized."""
        content = "ABC123 XYZ A1B2C3"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        for expected in ["ABC123", "XYZ", "A1B2C3"]:
            self.assertEqual(tokenizer.getToken(), CoreTokenizer.IDENTIFIER)
            self.assertEqual(tokenizer.idName(), expected)
            tokenizer.skipToken()

    def test_mixed_tokens(self):
        """Test a mixture of different token types."""
        content = "program int ABC; ABC = 123;"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        expected_sequence = [
            (1, None),      # program
            (4, None),      # int
            (32, "ABC"),    # ABC
            (12, None),     # ;
            (32, "ABC"),    # ABC
            (14, None),     # =
            (31, 123),      # 123
            (12, None),     # ;
        ]
        
        for token_num, value in expected_sequence:
            self.assertEqual(tokenizer.getToken(), token_num)
            if token_num == CoreTokenizer.INTEGER:
                self.assertEqual(tokenizer.intVal(), value)
            elif token_num == CoreTokenizer.IDENTIFIER:
                self.assertEqual(tokenizer.idName(), value)
            tokenizer.skipToken()

    def test_error_token(self):
        """Test handling of invalid tokens."""
        content = "program abc" 
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        self.assertEqual(tokenizer.getToken(), 1)  
        tokenizer.skipToken()
        self.assertEqual(tokenizer.getToken(), CoreTokenizer.ERROR)

    def test_empty_lines(self):
        """Test handling of empty lines."""
        content = "\n\nprogram\n\nint"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        self.assertEqual(tokenizer.getToken(), 1) 
        tokenizer.skipToken()
        self.assertEqual(tokenizer.getToken(), 4) 

    def test_whitespace(self):
        """Test handling of various whitespace combinations."""
        content = "program    int   ABC   =  123  ;"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        expected_sequence = [1, 4, 32, 14, 31, 12]  # program, int, ABC, =, 123, ;
        for expected in expected_sequence:
            self.assertEqual(tokenizer.getToken(), expected)
            tokenizer.skipToken()

    def test_end_of_file(self):
        """Test if EOF is properly detected."""
        content = "program"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        self.assertEqual(tokenizer.getToken(), 1) 
        tokenizer.skipToken()
        self.assertEqual(tokenizer.getToken(), CoreTokenizer.EOF)

    def test_intVal_error(self):
        """Test error handling when calling intVal on non-integer token."""
        content = "ABC"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        with self.assertRaises(SystemExit):
            tokenizer.intVal()

    def test_idName_error(self):
        """Test error handling when calling idName on non-identifier token."""
        content = "123"
        filename = self.create_temp_file(content)
        tokenizer = CoreTokenizer(filename)
        
        with self.assertRaises(SystemExit):
            tokenizer.idName()

    def test_getToken_consecutive_calls(self):
        """Test that consecutive getToken calls return the same token without advancing."""
        tokenizer = self.create_tokenizer("program")
        
        first_token = tokenizer.getToken()
        second_token = tokenizer.getToken()
        third_token = tokenizer.getToken()
        
        self.assertEqual(first_token, 1)
        self.assertEqual(second_token, 1)
        self.assertEqual(third_token, 1)
        
        self.assertEqual(tokenizer.current_pos, 0)

    def test_skipToken_advances_position(self):
        """Test that skipToken properly advances to the next token."""
        tokenizer = self.create_tokenizer("program int")
        
        self.assertEqual(tokenizer.getToken(), 1)  # 'program'
        
        tokenizer.skipToken()
        
        self.assertEqual(tokenizer.getToken(), 4)  # 'int'
        
        self.assertEqual(tokenizer.current_pos, 1)

    def test_intVal_specific_value(self):
        """Test that intVal returns the correct integer value."""
        tokenizer = self.create_tokenizer("12345")
        
        self.assertEqual(tokenizer.getToken(), CoreTokenizer.INTEGER)
        
        self.assertEqual(tokenizer.intVal(), 12345)
        
        self.assertIsInstance(tokenizer.intVal(), int)

    def test_idName_specific_value(self):
        """Test that idName returns the correct identifier string."""
        tokenizer = self.create_tokenizer("ABC123")
        
        self.assertEqual(tokenizer.getToken(), CoreTokenizer.IDENTIFIER)
        
        self.assertEqual(tokenizer.idName(), "ABC123")
        
        self.assertIsInstance(tokenizer.idName(), str)

if __name__ == '__main__':
    unittest.main()