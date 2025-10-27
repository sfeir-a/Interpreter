class CoreTokenizer:
    RESERVED_WORDS = {
        'program': 1, 'begin': 2, 'end': 3, 'int': 4, 
        'if': 5, 'then': 6, 'else': 7, 'while': 8, 
        'loop': 9, 'read': 10, 'write': 11
    }
    
    SPECIAL_SYMBOLS = {
        ';': 12, ',': 13, '=': 14, '!': 15, '[': 16, ']': 17,
        '&&': 18, '||': 19, '(': 20, ')': 21, '+': 22, '-': 23,
        '*': 24, '!=': 25, '==': 26, '<': 27, '>': 28, '<=': 29, '>=': 30
    }
    
    INTEGER = 31
    IDENTIFIER = 32
    EOF = 33
    ERROR = 34
    
    def __init__(self, filename):
        self.filename = filename
        self.file = None
        self.tokens = []  
        self.token_values = []  
        self.current_pos = 0  
        self.open_file()
        self.tokenize_line()
    
    def __del__(self):
        """Destructor to ensure file is closed."""
        self.close_file()
    
    def open_file(self):
        """Open the input file."""
        try:
            self.file = open(self.filename, 'r')
        except Exception as e:
            print(f"Error opening file: {e}")
            exit(1)
    
    def close_file(self):
        """Close the input file if it's open."""
        if self.file:
            self.file.close()
            self.file = None
    
    def tokenize_line(self):
        """Read and tokenize the next non-empty line from the file."""
        self.tokens = []
        self.token_values = []
        self.current_pos = 0
        
        while True:
            line = self.file.readline()
            if not line:  
                self.tokens.append(self.EOF)
                self.token_values.append("EOF")
                self.close_file()  
                return
            
            line = line.strip()
            if not line:  
                continue
            
            i = 0
            while i < len(line):
                while i < len(line) and line[i].isspace():
                    i += 1
                if i >= len(line):
                    break
                
                token_found = False
                
                # Try special symbols 
                if i < len(line) - 1:
                    two_chars = line[i:i+2]
                    if two_chars in self.SPECIAL_SYMBOLS:
                        self.tokens.append(self.SPECIAL_SYMBOLS[two_chars])
                        self.token_values.append(two_chars)
                        i += 2
                        token_found = True
                
                if not token_found and line[i] in self.SPECIAL_SYMBOLS:
                    self.tokens.append(self.SPECIAL_SYMBOLS[line[i]])
                    self.token_values.append(line[i])
                    i += 1
                    token_found = True
                
                # Try integers
                elif not token_found and line[i].isdigit():
                    num = ""
                    while i < len(line) and line[i].isdigit():
                        num += line[i]
                        i += 1
                    self.tokens.append(self.INTEGER)
                    self.token_values.append(num)
                    token_found = True
                
                # Try identifiers and reserved words
                elif not token_found and line[i].isupper():
                    id_str = ""
                    while i < len(line) and (line[i].isupper() or line[i].isdigit()):
                        id_str += line[i]
                        i += 1
                    self.tokens.append(self.IDENTIFIER)
                    self.token_values.append(id_str)
                    token_found = True
                
                # Try reserved words
                elif not token_found and line[i].islower():
                    word = ""
                    start = i
                    while i < len(line) and line[i].islower():
                        word += line[i]
                        i += 1
                    if word in self.RESERVED_WORDS:
                        self.tokens.append(self.RESERVED_WORDS[word])
                        self.token_values.append(word)
                        token_found = True
                    else:
                        self.tokens.append(self.ERROR)
                        self.token_values.append(line[start:])
                        return
                
                if not token_found:
                    self.tokens.append(self.ERROR)
                    self.token_values.append(line[i:])
                    return
            
            break  
    
    def getToken(self):
        """Return the token number of the current token."""
        if self.current_pos >= len(self.tokens):
            return self.EOF
        return self.tokens[self.current_pos]
    
    def skipToken(self):
        """Move to the next token."""
        if self.getToken() in [self.EOF, self.ERROR]:
            return
        
        self.current_pos += 1
        if self.current_pos >= len(self.tokens):
            self.tokenize_line()
    
    def intVal(self):
        """Return the integer value of the current token if it's an integer."""
        if self.getToken() != self.INTEGER:
            print("Error: Called intVal when current token is not an integer")
            exit(1)
        return int(self.token_values[self.current_pos])
    
    def idName(self):
        """Return the name of the current token if it's an identifier."""
        if self.getToken() != self.IDENTIFIER:
            print("Error: Called idName when current token is not an identifier")
            exit(1)
        return self.token_values[self.current_pos]

def main():
    import sys
    if len(sys.argv) != 2:
        print("Usage: python tokenizer.py <input_file>")
        sys.exit(1)
    
    tokenizer = CoreTokenizer(sys.argv[1])
    
    while True:
        token = tokenizer.getToken()
        print(token)
        
        if token in [CoreTokenizer.EOF, CoreTokenizer.ERROR]:
            if token == CoreTokenizer.ERROR:
                print(f"Error: Invalid token: {tokenizer.token_values[tokenizer.current_pos - 1]}")
            break
        
        tokenizer.skipToken()

if __name__ == "__main__":
    main()