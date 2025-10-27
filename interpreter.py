import sys
from tokenizer import CoreTokenizer

# Abstract Syntax Tree representation for Core language
class Node:
    """Base class for all AST nodes"""
    def parse(self, tokenizer):
        pass
    
    def print(self, indent=0):
        pass
    
    def execute(self, state):
        pass

class Program(Node):
    """Program node representing the entire Core program"""
    def __init__(self):
        self.declarations = []
        self.statement_sequence = None
    
    def parse(self, tokenizer):
        # Parse 'program'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['program']:
            print("Error: Expected 'program' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse declarations
        self.declarations = []
        while tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['int']:
            tokenizer.skipToken()  # Skip 'int'
        
            # Parse comma-separated list of identifiers
            while True:
                if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
                    print("Error: Expected identifier in declaration")
                    exit(1)
            
                decl = Declaration()
                decl.name = tokenizer.idName()  # Get identifier name
            
                # Check for duplicate variable declarations
                for prev_decl in self.declarations:
                    if prev_decl.name == decl.name:
                        print(f"Error: Variable '{decl.name}' declared multiple times")
                        exit(1)
            
                self.declarations.append(decl)
                tokenizer.skipToken()  # Skip identifier
            
                # Check for comma or semicolon
                if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS[',']:
                    tokenizer.skipToken()  # Skip comma and continue with next identifier
                elif tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS[';']:
                    tokenizer.skipToken()  # Skip semicolon
                    break  # End of this declaration
                else:
                    print("Error: Expected ',' or ';' after identifier in declaration")
                    exit(1)
        
        # Parse 'begin'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['begin']:
            print("Error: Expected 'begin' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse statement sequence
        self.statement_sequence = StatementSequence()
        self.statement_sequence.parse(tokenizer)
        
        # Parse 'end'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['end']:
            print("Error: Expected 'end' token")
            exit(1)
        tokenizer.skipToken()
        
        # Check for EOF
        if tokenizer.getToken() != CoreTokenizer.EOF:
            print("Error: Expected end of file")
            exit(1)
    
    def print(self, indent=0):
        print("program")
        for declaration in self.declarations:
            declaration.print(indent + 2)
        print("begin")
        self.statement_sequence.print(indent + 2)
        print("end")
    
    def execute(self, input_file=None):
        # Initialize execution state with input file for read statements
        state = ExecutionState(input_file)
        
        # Initialize declared variables in state
        for declaration in self.declarations:
            state.declare_variable(declaration.name)
        
        # Execute statement sequence
        self.statement_sequence.execute(state)
        
class Declaration(Node):
    """Declaration node for variable declaration"""
    def __init__(self):
        self.name = None
    
    def parse(self, tokenizer):
        # Parse 'int'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['int']:
            print("Error: Expected 'int' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse identifier name
        if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
            print("Error: Expected identifier in declaration")
            exit(1)
        self.name = tokenizer.idName()
        tokenizer.skipToken()
        
         # Check for comma or semicolon
        if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS[',']:
            # Handle case where there's a comma - just return current declaration
            # and let Program class handle the next declaration
            return
        
        # Parse semicolon
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ',' or ';' after declaration")
            exit(1)
        tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + f"int {self.name};")

class StatementSequence(Node):
    """Statement sequence node representing a sequence of statements"""
    def __init__(self):
        self.statements = []
    
    def parse(self, tokenizer):
        # Parse first statement
        statement = self.parse_statement(tokenizer)
        self.statements.append(statement)
        
        # Parse additional statements if any
        while tokenizer.getToken() in [
            CoreTokenizer.IDENTIFIER,
            CoreTokenizer.RESERVED_WORDS['if'],
            CoreTokenizer.RESERVED_WORDS['while'],
            CoreTokenizer.RESERVED_WORDS['read'],
            CoreTokenizer.RESERVED_WORDS['write']
        ]:
            statement = self.parse_statement(tokenizer)
            self.statements.append(statement)
    
    def parse_statement(self, tokenizer):
        """Parse a single statement"""
        if tokenizer.getToken() == CoreTokenizer.IDENTIFIER:
            stmt = AssignmentStatement()
        elif tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['if']:
            stmt = IfStatement()
        elif tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['while']:
            stmt = WhileStatement()
        elif tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['read']:
            stmt = ReadStatement()
        elif tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['write']:
            stmt = WriteStatement()
        else:
            print(f"Error: Expected statement, got token {tokenizer.getToken()}")
            exit(1)
        
        stmt.parse(tokenizer)
        return stmt
    
    def print(self, indent=0):
        for statement in self.statements:
            statement.print(indent)
    
    def execute(self, state):
        for statement in self.statements:
            statement.execute(state)

class AssignmentStatement(Node):
    """Assignment statement node (ID = Expr)"""
    def __init__(self):
        self.id_name = None
        self.expression = None
    
    def parse(self, tokenizer):
        # Parse identifier
        if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
            print("Error: Expected identifier in assignment")
            exit(1)
        self.id_name = tokenizer.idName()
        tokenizer.skipToken()
        
        # Parse '='
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS['=']:
            print("Error: Expected '=' in assignment")
            exit(1)
        tokenizer.skipToken()
        
        # Parse expression
        self.expression = Expression()
        self.expression.parse(tokenizer)
        
        # Parse ';'
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ';' after assignment")
            exit(1)
        tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + f"{self.id_name} = ", end="")
        self.expression.print()
        print(";")
    
    def execute(self, state):
        # Check if variable is declared
        if not state.is_variable_declared(self.id_name):
            print(f"Error: Undeclared variable '{self.id_name}' used")
            exit(1)
        
        # Evaluate expression and assign result to variable
        value = self.expression.evaluate(state)
        state.set_variable(self.id_name, value)

class IfStatement(Node):
    """If statement node"""
    def __init__(self):
        self.condition = None
        self.then_statements = None
        self.else_statements = None
    
    def parse(self, tokenizer):
        # Parse 'if'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['if']:
            print("Error: Expected 'if' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse condition
        self.condition = Condition()
        self.condition.parse(tokenizer)
        
        # Parse 'then'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['then']:
            print("Error: Expected 'then' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse then statements
        self.then_statements = StatementSequence()
        self.then_statements.parse(tokenizer)
        
        # Parse 'else'
        if tokenizer.getToken() == CoreTokenizer.RESERVED_WORDS['else']:
            tokenizer.skipToken()
            
            # Parse else statements
            self.else_statements = StatementSequence()
            self.else_statements.parse(tokenizer)
        
        # Parse 'end'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['end']:
            print("Error: Expected 'end' token in if statement")
            exit(1)
        tokenizer.skipToken()
        
        # Parse ';'
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ';' after if statement")
            exit(1)
        tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + "if ", end="")
        self.condition.print()
        print(" then")
        self.then_statements.print(indent + 2)
        if self.else_statements:
            print(" " * indent + "else")
            self.else_statements.print(indent + 2)
        print(" " * indent + "end;")
    
    def execute(self, state):
        if self.condition.evaluate(state):
            self.then_statements.execute(state)
        elif self.else_statements:
            self.else_statements.execute(state)

class WhileStatement(Node):
    """While statement node"""
    def __init__(self):
        self.condition = None
        self.body = None
    
    def parse(self, tokenizer):
        # Parse 'while'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['while']:
            print("Error: Expected 'while' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse condition
        self.condition = Condition()
        self.condition.parse(tokenizer)
        
        # Parse 'loop'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['loop']:
            print("Error: Expected 'loop' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse loop body
        self.body = StatementSequence()
        self.body.parse(tokenizer)
        
        # Parse 'end'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['end']:
            print("Error: Expected 'end' token in while statement")
            exit(1)
        tokenizer.skipToken()
        
        # Parse ';'
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ';' after while statement")
            exit(1)
        tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + "while ", end="")
        self.condition.print()
        print(" loop")
        self.body.print(indent + 2)
        print(" " * indent + "end;")
    
    def execute(self, state):
        while self.condition.evaluate(state):
            self.body.execute(state)

class ReadStatement(Node):
    """Read statement node"""
    def __init__(self):
        self.id_list = []
    
    def parse(self, tokenizer):
        # Parse 'read'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['read']:
            print("Error: Expected 'read' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse identifier list
        self.parse_id_list(tokenizer)
        
        # Parse ';'
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ';' after read statement")
            exit(1)
        tokenizer.skipToken()
    
    def parse_id_list(self, tokenizer):
        # Parse first identifier
        if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
            print("Error: Expected identifier in read statement")
            exit(1)
        self.id_list.append(tokenizer.idName())
        tokenizer.skipToken()
        
        # Parse additional identifiers if any
        while tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS[',']:
            tokenizer.skipToken()
            
            if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
                print("Error: Expected identifier after ',' in read statement")
                exit(1)
            self.id_list.append(tokenizer.idName())
            tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + "read ", end="")
        print(", ".join(self.id_list), end="")
        print(";")
    
    def execute(self, state):
        for id_name in self.id_list:
            # Check if variable is declared
            if not state.is_variable_declared(id_name):
                print(f"Error: Undeclared variable '{id_name}' used in read statement")
                exit(1)
            
            # Read value from input file
            value = state.read_next_value()
            if value is None:
                print("Error: Attempted to read from empty input file")
                exit(1)
            
            # Assign value to variable
            state.set_variable(id_name, value)

class WriteStatement(Node):
    """Write statement node"""
    def __init__(self):
        self.id_list = []
    
    def parse(self, tokenizer):
        # Parse 'write'
        if tokenizer.getToken() != CoreTokenizer.RESERVED_WORDS['write']:
            print("Error: Expected 'write' token")
            exit(1)
        tokenizer.skipToken()
        
        # Parse identifier list
        self.parse_id_list(tokenizer)
        
        # Parse ';'
        if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[';']:
            print("Error: Expected ';' after write statement")
            exit(1)
        tokenizer.skipToken()
    
    def parse_id_list(self, tokenizer):
        # Parse first identifier
        if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
            print("Error: Expected identifier in write statement")
            exit(1)
        self.id_list.append(tokenizer.idName())
        tokenizer.skipToken()
        
        # Parse additional identifiers if any
        while tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS[',']:
            tokenizer.skipToken()
            
            if tokenizer.getToken() != CoreTokenizer.IDENTIFIER:
                print("Error: Expected identifier after ',' in write statement")
                exit(1)
            self.id_list.append(tokenizer.idName())
            tokenizer.skipToken()
    
    def print(self, indent=0):
        print(" " * indent + "write ", end="")
        print(", ".join(self.id_list), end="")
        print(";")
    
    def execute(self, state):
        for id_name in self.id_list:
            # Check if variable is declared
            if not state.is_variable_declared(id_name):
                print(f"Error: Undeclared variable '{id_name}' used in write statement")
                exit(1)
            
            # Check if variable is initialized
            if not state.is_variable_initialized(id_name):
                print(f"Error: Uninitialized variable '{id_name}' used in write statement")
                exit(1)
            
            # Write variable value to output
            value = state.get_variable(id_name)
            print(f"{id_name} = {value}")

class Expression(Node):
    """Expression node"""
    def __init__(self):
        self.term = None
        self.op = None  # '+' or '-' or None
        self.expression = None
    
    def parse(self, tokenizer):
        # Parse first term
        self.term = Term()
        self.term.parse(tokenizer)
        
        # Check for '+' or '-'
        if tokenizer.getToken() in [CoreTokenizer.SPECIAL_SYMBOLS['+'], CoreTokenizer.SPECIAL_SYMBOLS['-']]:
            self.op = '+' if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['+'] else '-'
            tokenizer.skipToken()
            
            # Parse rest of expression
            self.expression = Expression()
            self.expression.parse(tokenizer)
    
    def print(self, is_nested=False):
        self.term.print()
        if self.op:
            print(f" {self.op} ", end="")
            self.expression.print()
    
    def evaluate(self, state):
        term_value = self.term.evaluate(state)
        
        if not self.op:
            return term_value
        
        expr_value = self.expression.evaluate(state)
        if self.op == '+':
            return term_value + expr_value
        else:  # self.op == '-'
            return term_value - expr_value

class Term(Node):
    """Term node"""
    def __init__(self):
        self.factor = None
        self.op = None  # '*' or None
        self.term = None
    
    def parse(self, tokenizer):
        # Parse factor
        self.factor = Factor()
        self.factor.parse(tokenizer)
        
        # Check for '*'
        if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['*']:
            self.op = '*'
            tokenizer.skipToken()
            
            # Parse rest of term
            self.term = Term()
            self.term.parse(tokenizer)
    
    def print(self):
        self.factor.print()
        if self.op:
            print(f" {self.op} ", end="")
            self.term.print()
    
    def evaluate(self, state):
        factor_value = self.factor.evaluate(state)
        
        if not self.op:
            return factor_value
        
        term_value = self.term.evaluate(state)
        return factor_value * term_value

class Factor(Node):
    """Factor node"""
    def __init__(self):
        self.value = None
        self.type = None  # 'id', 'int', or 'expr'
    
    def parse(self, tokenizer):
        if tokenizer.getToken() == CoreTokenizer.IDENTIFIER:
            # Parse identifier
            self.type = 'id'
            self.value = tokenizer.idName()
            tokenizer.skipToken()
        elif tokenizer.getToken() == CoreTokenizer.INTEGER:
            # Parse integer
            self.type = 'int'
            self.value = tokenizer.intVal()
            tokenizer.skipToken()
        elif tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['(']:
            # Parse '('
            tokenizer.skipToken()
            
            # Parse expression
            self.type = 'expr'
            self.value = Expression()
            self.value.parse(tokenizer)
            
            # Parse ')'
            if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[')']:
                print(f"Expected ')', found token: {tokenizer.getToken()}, value: {tokenizer.token_values[tokenizer.current_pos] if tokenizer.current_pos < len(tokenizer.token_values) else 'unknown'}")

                print("Error: Expected ')' after expression")
                exit(1)
            tokenizer.skipToken()
        else:
            print(f"Error: Expected identifier, integer, or '(' in factor, got token {tokenizer.getToken()}")
            exit(1)
    
    def print(self):
        if self.type == 'id':
            print(self.value, end="")
        elif self.type == 'int':
            print(self.value, end="")
        else:  # self.type == 'expr'
            print("(", end="")
            self.value.print()
            print(")", end="")
    
    def evaluate(self, state):
        if self.type == 'id':
            # Check if variable is declared
            if not state.is_variable_declared(self.value):
                print(f"Error: Undeclared variable '{self.value}' used")
                exit(1)
            
            # Check if variable is initialized
            if not state.is_variable_initialized(self.value):
                print(f"Error: Uninitialized variable '{self.value}' used")
                exit(1)
            
            return state.get_variable(self.value)
        elif self.type == 'int':
            return self.value
        else:  # self.type == 'expr'
            return self.value.evaluate(state)

class Condition(Node):
    """Condition node"""
    def __init__(self):
        self.left = None
        self.op = None
        self.right = None
        self.nested_condition = None
        self.condition_op = None  # '&&' or '||' or None
    
    def parse(self, tokenizer):
        # Check for negation first
        if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['!']:
            # Parse '!'
            tokenizer.skipToken()
            
            # Parse '['
            if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS['[']:
                print("Error: Expected '[' after '!'")
                exit(1)
            tokenizer.skipToken()
            
            # Parse nested condition
            self.nested_condition = Condition()
            self.nested_condition.parse(tokenizer)
            
            # Parse ']'
            if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[']']:
                print("Error: Expected ']' after condition")
                exit(1)
            tokenizer.skipToken()
            return
        
        # Check for parenthesized/bracketed condition
        if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['[']: 
            # Parse '['
            tokenizer.skipToken()
            
            # Parse nested condition
            self.nested_condition = Condition()
            self.nested_condition.parse(tokenizer)
            
            # Parse ']'
            if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[']']:
                print("Error: Expected ']' after condition")
                exit(1)
            tokenizer.skipToken()
            
            # Check for '&&' or '||'
            if tokenizer.getToken() in [CoreTokenizer.SPECIAL_SYMBOLS['&&'], CoreTokenizer.SPECIAL_SYMBOLS['||']]:
                self.condition_op = '&&' if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['&&'] else '||'
                tokenizer.skipToken()
                
                # Parse '['
                if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS['[']:
                    print("Error: Expected '[' after '&&' or '||'")
                    exit(1)
                tokenizer.skipToken()
                
                # Parse right condition
                self.right = Condition()
                self.right.parse(tokenizer)
                
                # Parse ']'
                if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[']']:
                    print("Error: Expected ']' after condition")
                    exit(1)
                tokenizer.skipToken()
            return
        
        # Handle cases with parentheses instead of brackets
        parens_mode = False
        if tokenizer.getToken() == CoreTokenizer.SPECIAL_SYMBOLS['(']: 
            parens_mode = True
            tokenizer.skipToken()
        
        # Parse comparison (simple condition)
        self.left = Expression()
        self.left.parse(tokenizer)
        
        # Parse comparison operator
        if tokenizer.getToken() in [
            CoreTokenizer.SPECIAL_SYMBOLS['!='], 
            CoreTokenizer.SPECIAL_SYMBOLS['=='],
            CoreTokenizer.SPECIAL_SYMBOLS['<'],
            CoreTokenizer.SPECIAL_SYMBOLS['>'],
            CoreTokenizer.SPECIAL_SYMBOLS['<='],
            CoreTokenizer.SPECIAL_SYMBOLS['>=']
        ]:
            token_to_op = {
                CoreTokenizer.SPECIAL_SYMBOLS['!=']: '!=',
                CoreTokenizer.SPECIAL_SYMBOLS['==']: '==',
                CoreTokenizer.SPECIAL_SYMBOLS['<']: '<',
                CoreTokenizer.SPECIAL_SYMBOLS['>']: '>',
                CoreTokenizer.SPECIAL_SYMBOLS['<=']: '<=',
                CoreTokenizer.SPECIAL_SYMBOLS['>=']: '>='
            }
            self.op = token_to_op[tokenizer.getToken()]
            tokenizer.skipToken()
        else:
            print("Error: Expected comparison operator")
            exit(1)
        
        # Parse right expression
        self.right = Expression()
        self.right.parse(tokenizer)
        
        # If we're in parens mode, we need to check for closing parenthesis
        if parens_mode:
            if tokenizer.getToken() != CoreTokenizer.SPECIAL_SYMBOLS[')']:
                print(f"Expected ')', found token: {tokenizer.getToken()}, value: {tokenizer.token_values[tokenizer.current_pos]}")
                print("Error: Expected ')' after condition")
                exit(1)
            tokenizer.skipToken()
    
    def print(self):
        if self.nested_condition and not self.condition_op and not self.op:
            if self.left is None:  # This is a negation
                print("![", end="")
                self.nested_condition.print()
                print("]", end="")
            else:
                print("[", end="")
                self.nested_condition.print()
                print("]", end="")
        elif self.nested_condition and self.condition_op:
            print("[", end="")
            self.nested_condition.print()
            print(f"] {self.condition_op} [", end="")
            self.right.print()
            print("]", end="")
        else:
            self.left.print()
            print(f" {self.op} ", end="")
            self.right.print()
    
    def evaluate(self, state):
        if self.nested_condition and not self.condition_op and not self.op:
            if self.left is None:  # This is a negation
                return not self.nested_condition.evaluate(state)
            else:
                return self.nested_condition.evaluate(state)
        elif self.nested_condition and self.condition_op:
            left_value = self.nested_condition.evaluate(state)
            right_value = self.right.evaluate(state)
            
            if self.condition_op == '&&':
                return left_value and right_value
            else:  # self.condition_op == '||'
                return left_value or right_value
        else:
            left_value = self.left.evaluate(state)
            right_value = self.right.evaluate(state)
            
            if self.op == '!=':
                return left_value != right_value
            elif self.op == '==':
                return left_value == right_value
            elif self.op == '<':
                return left_value < right_value
            elif self.op == '>':
                return left_value > right_value
            elif self.op == '<=':
                return left_value <= right_value
            else:  # self.op == '>='
                return left_value >= right_value

class ExecutionState:
    """Maintains execution state including variables and input file"""
    def __init__(self, input_file=None):
        self.variables = {}  # Stores variable values
        self.initialized = set()  # Tracks which variables have been initialized
        self.input_file = None
        self.input_lines = []
        
        if input_file:
            try:
                with open(input_file, 'r') as file:
                    self.input_lines = file.read().strip().splitlines()
            except Exception as e:
                print(f"Error opening input file: {e}")
                exit(1)
    
    def declare_variable(self, name):
        """Declare a variable (without initializing it)"""
        self.variables[name] = None
    
    def is_variable_declared(self, name):
        """Check if a variable has been declared"""
        return name in self.variables
    
    def set_variable(self, name, value):
        """Set the value of a variable and mark it as initialized"""
        if name not in self.variables:
            print(f"Error: Undeclared variable '{name}'")
            exit(1)
        
        self.variables[name] = value
        self.initialized.add(name)
    
    def get_variable(self, name):
        """Get the value of a variable"""
        if name not in self.variables:
            print(f"Error: Undeclared variable '{name}'")
            exit(1)
        
        if name not in self.initialized:
            print(f"Error: Uninitialized variable '{name}'")
            exit(1)
        
        return self.variables[name]
    
    def is_variable_initialized(self, name):
        """Check if a variable has been initialized"""
        return name in self.initialized
    
    def read_next_value(self):
        """Read next integer value from input file"""
        if not self.input_lines:
            return None
        
        value = self.input_lines.pop(0)
        try:
            return int(value)
        except ValueError:
            print(f"Error: Invalid integer value in input file: '{value}'")
            exit(1)

def main():
    # Check command line arguments
    if len(sys.argv) != 3:
        print("Usage: python interpreter.py <program_file> <input_file>")
        exit(1)
    
    program_file = sys.argv[1]
    input_file = sys.argv[2]
    
    # Create tokenizer
    tokenizer = CoreTokenizer(program_file)
    
    # Create and parse program
    program = Program()
    program.parse(tokenizer)
    
    # Print program
    program.print()
    
    print("\nExecution:")
    
    # Execute program
    program.execute(input_file)

if __name__ == "__main__":
    main()