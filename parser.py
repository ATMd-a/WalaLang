"""
WalaLang LL(1) Recursive Descent Parser
Group 9 - Automata Theory and Formal Languages

**WalaLang LL(1) Recursive Descent Parser
(Combined Explanation + Code Documentation)**

1. Overview

The WalaLang parser is implemented as a top-down LL(1) recursive descent parser, meaning it processes tokens from left to right and relies on a single-token lookahead to choose productions. This structure keeps parsing predictable, efficient, and directly connected to WalaLang’s grammar.
Internally, the parser conceptually uses:
Parse Stack – The sequence of grammar symbols it needs to process
Input Buffer – The stream of tokens coming from the lexer
In code, these structures are implicit:
The call stack replaces the parse stack
The current_token pointer replaces the input buffer
This design ensures that every grammar rule maps directly to a parsing function.

2. LL(1) Parsing Workflow

At every step, the parser performs this decision cycle:

STEP 1 — Look at the current token
Example:
Current Token: VAR
Stack Goal: <Statement>

STEP 2 — Choose the grammar rule
The parser selects a rule whose FIRST set contains the lookahead token.
Example:
FIRST(<Declaration>) = { VAR }
→ Since token = VAR, apply <Statement> → <Declaration>

STEP 3 — Expand the non-terminal
<Declaration> → VAR <Type> ID ASSIGN_OP <Expression> SEMICOLON

STEP 4 — Match terminals
If the top of the stack matches the token:
Stack: VAR
Input: VAR
Action: match and consume

STEP 5 — Repeat
Continue until:
Stack empty & input empty → ACCEPT
Mismatch → SYNTAX ERROR


3. Example: Parsing

"var numero age = 25;"

Initial

Input: [VAR] [NUMERO_TYPE] [ID] [=] [25] [;]
Stack: <Statement>

Step-by-step
Lookahead = VAR → choose <Statement> → <Declaration>
Expand <Declaration>
Stack: VAR <Type> ID ASSIGN_OP <Expression> SEMICOLON
Match VAR ✓
Lookahead = NUMERO_TYPE → expand <Type>
Match NUMERO_TYPE ✓
Match ID ✓
Match ASSIGN_OP ✓
Match NUM_LITERAL ✓
Match SEMICOLON ✓

Final

Input: []
Stack: []
ACCEPT ✓

4. Operator Precedence

Precedence is enforced by the hierarchy:
<Expression> → <Term> <ExprTail>
<Term>       → <Factor> <TermTail>

This ensures:
Multiplication/division bind tighter (<Term>)
Addition/subtraction apply later (<ExprTail>)
Parentheses override all (<Factor>)

Example: x plus y times z

The tree forms as:

    <Expression>
    /          \
<Term>      <ExprTail>
   |        /    |    \
<Factor>  PLUS <Term> <ExprTail>
   |           /    \
  x       <Factor> TIMES <Factor>
              y          z

Result:
x + (y * z)

5. Error Handling

The parser stops immediately on mismatch and reports:
line number
column
expected token
actual token

Example:
Input: var numero age 25;   (missing '=')

Error:
Parse Error at line 1, column 15:
Expected ASSIGN_OP, got NUM_LITERAL

This prevents cascading errors and points students exactly to the mistake.

6. Why LL(1) Works Well for WalaLang

Single lookahead is enough because Filipino keywords are uniquely shaped
Matches natural reading direction
Grammar has no FIRST-set conflicts, allowing deterministic rule selection
Direct mapping to code, making the parser maintainable

7. Combined WalaLang Parser Code (Fully Integrated)

Below is the full parser implementation, already consistent with the LL(1) explanation above and using the same mechanisms described:
"""

# ====================
# TOKEN DEFINITIONS
# ====================

class Token:
    def __init__(self, type, value, line=1, column=1):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
    
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', {self.line}:{self.column})"


# Token Type Constants
# Keywords
VAR = 'VAR'
NUMERO_TYPE = 'NUMERO_TYPE'
TEXTO_TYPE = 'TEXTO_TYPE'
BOOL_TYPE = 'BOOL_TYPE'
NULL_TYPE = 'NULL_TYPE'
CONSTANT = 'CONSTANT'
IF = 'IF'
ELSE = 'ELSE'
ELSE_IF = 'ELSE_IF'
WHILE = 'WHILE'
FOR = 'FOR'
FUNCTION = 'FUNCTION'
RETURN = 'RETURN'
CLASS = 'CLASS'
IMPORT = 'IMPORT'
TRY = 'TRY'
CATCH = 'CATCH'
THROW = 'THROW'
PRINT = 'PRINT'

# Operators
ASSIGN_OP = 'ASSIGN_OP'
PLUS_OP = 'PLUS_OP'
MINUS_OP = 'MINUS_OP'
TIMES_OP = 'TIMES_OP'
DIVIDE_OP = 'DIVIDE_OP'
POWER_OP = 'POWER_OP'
MODULO_OP = 'MODULO_OP'
EQUAL_OP = 'EQUAL_OP'
NOT_EQUAL_OP = 'NOT_EQUAL_OP'
APPROX_OP = 'APPROX_OP'
AND_OP = 'AND_OP'
OR_OP = 'OR_OP'
NOT_OP = 'NOT_OP'
REL_OP = 'REL_OP'

# Identifiers & Literals
ID = 'ID'
NUM_LITERAL = 'NUM_LITERAL'
FLOAT_LITERAL = 'FLOAT_LITERAL'
STRING_LITERAL = 'STRING_LITERAL'
BOOL_LITERAL = 'BOOL_LITERAL'
NULL_LITERAL = 'NULL_LITERAL'

# Delimiters
LPAREN = 'LPAREN'
RPAREN = 'RPAREN'
LBRACE = 'LBRACE'
RBRACE = 'RBRACE'
LBRACKET = 'LBRACKET'
RBRACKET = 'RBRACKET'
SEMICOLON = 'SEMICOLON'
COMMA = 'COMMA'
DOT = 'DOT'

# Special
EOF = 'EOF'


# ====================
# PARSER CLASS
# ====================

class WalaLangParser:
    def __init__(self, tokens):
        """Initialize parser with token list"""
        self.tokens = tokens
        self.position = 0
        self.current_token = tokens[0] if tokens else Token(EOF, '', 0, 0)
    
    # ==================
    # UTILITY METHODS
    # ==================
    
    def error(self, message):
        """Raise syntax error with line/column info"""
        raise SyntaxError(
            f"Parse Error at line {self.current_token.line}, "
            f"column {self.current_token.column}: {message}\n"
            f"Current token: {self.current_token}"
        )
    
    def match(self, expected_type):
        """Match current token and advance to next"""
        if self.current_token.type == expected_type:
            matched_token = self.current_token
            self.position += 1
            if self.position < len(self.tokens):
                self.current_token = self.tokens[self.position]
            else:
                self.current_token = Token(EOF, '', 0, 0)
            return matched_token
        else:
            self.error(f"Expected {expected_type}, got {self.current_token.type}")
    
    def peek(self):
        """Look at current token without consuming it"""
        return self.current_token.type
    
    # ==================
    # PROGRAM STRUCTURE
    # ==================
    
    def parse(self):
        """Entry point: <Program> ::= <ImportStmt> <StatementList>"""
        print("Starting parse...")
        self.parse_import_stmt()
        self.parse_statement_list()
        self.match(EOF)
        print("Parse successful!")
        return True
    
    def parse_import_stmt(self):
        """<ImportStmt> ::= IMPORT STRING_LITERAL SEMICOLON | ε"""
        if self.peek() == IMPORT:
            self.match(IMPORT)
            self.match(STRING_LITERAL)
            self.match(SEMICOLON)
        # else: epsilon production
    
    def parse_statement_list(self):
        """<StatementList> ::= <Statement> <StatementList> | ε"""
        first_of_statement = {
            VAR, CONSTANT, ID, IF, WHILE, FOR, FUNCTION, 
            CLASS, RETURN, LBRACE, PRINT, TRY
        }
        
        while self.peek() in first_of_statement:
            self.parse_statement()
        # else: epsilon production
    
    def parse_statement(self):
        """<Statement> ::= <Declaration> | <Assignment> | <PrintStmt> | 
                          <IfStatement> | <WhileStatement> | <ForStatement> |
                          <FunctionDef> | <ClassDef> | <ReturnStmt> | 
                          <Block> | <ConstDecl> | <TryCatch>"""
        token_type = self.peek()
        
        if token_type == VAR:
            self.parse_declaration()
        elif token_type == CONSTANT:
            self.parse_const_decl()
        elif token_type == ID:
            self.parse_assignment()
        elif token_type == PRINT:
            self.parse_print_stmt()
        elif token_type == IF:
            self.parse_if_statement()
        elif token_type == WHILE:
            self.parse_while_statement()
        elif token_type == FOR:
            self.parse_for_statement()
        elif token_type == FUNCTION:
            self.parse_function_def()
        elif token_type == CLASS:
            self.parse_class_def()
        elif token_type == RETURN:
            self.parse_return_stmt()
        elif token_type == LBRACE:
            self.parse_block()
        elif token_type == TRY:
            self.parse_try_catch()
        else:
            self.error(f"Unexpected token in statement: {token_type}")
    
    def parse_block(self):
        """<Block> ::= LBRACE <StatementList> RBRACE"""
        self.match(LBRACE)
        self.parse_statement_list()
        self.match(RBRACE)
    
    # ==================
    # DECLARATIONS
    # ==================
    
    def parse_declaration(self):
        """<Declaration> ::= VAR <Type> ID [ASSIGN_OP <Expression>] SEMICOLON"""
        self.match(VAR)
        self.parse_type()
        self.match(ID)
        if self.peek() == ASSIGN_OP:
            self.match(ASSIGN_OP)
            self.parse_expression()
        self.match(SEMICOLON)
    
    def parse_const_decl(self):
        """<ConstDecl> ::= CONSTANT <Type> ID ASSIGN_OP <Expression> SEMICOLON"""
        self.match(CONSTANT)
        self.parse_type()
        self.match(ID)
        self.match(ASSIGN_OP)
        self.parse_expression()
        self.match(SEMICOLON)
    
    def parse_type(self):
        """<Type> ::= NUMERO_TYPE | TEXTO_TYPE | BOOL_TYPE | NULL_TYPE"""
        if self.peek() in [NUMERO_TYPE, TEXTO_TYPE, BOOL_TYPE, NULL_TYPE]:
            self.match(self.peek())
        else:
            self.error(f"Expected type, got {self.peek()}")
    
    # ==================
    # CONTROL FLOW
    # ==================
    
    def parse_assignment(self):
        """<Assignment> ::= ID ASSIGN_OP <Expression> SEMICOLON"""
        self.match(ID)
        self.match(ASSIGN_OP)
        self.parse_expression()
        self.match(SEMICOLON)
    
    def parse_if_statement(self):
        """<IfStatement> ::= IF LPAREN <Condition> RPAREN <Block> <ElseOpt>"""
        self.match(IF)
        self.match(LPAREN)
        self.parse_condition()
        self.match(RPAREN)
        self.parse_block()
        self.parse_else_opt()
    
    def parse_else_opt(self):
        """<ElseOpt> ::= ELSE <Block> | ELSE_IF LPAREN <Condition> RPAREN <Block> <ElseOpt> | ε"""
        if self.peek() == ELSE:
            self.match(ELSE)
            self.parse_block()
        elif self.peek() == ELSE_IF:
            self.match(ELSE_IF)
            self.match(LPAREN)
            self.parse_condition()
            self.match(RPAREN)
            self.parse_block()
            self.parse_else_opt() 
        # else: epsilon production
    
    def parse_while_statement(self):
        """<WhileStatement> ::= WHILE LPAREN <Condition> RPAREN <Block>"""
        self.match(WHILE)
        self.match(LPAREN)
        self.parse_condition()
        self.match(RPAREN)
        self.parse_block()
    
    def parse_for_statement(self):
        """<ForStatement> ::= FOR LPAREN <Declaration> <Condition> SEMICOLON <Assignment> RPAREN <Block>"""
        self.match(FOR)
        self.match(LPAREN)
        self.parse_declaration()  
        self.parse_condition()
        self.match(SEMICOLON)
        self.match(ID)
        self.match(ASSIGN_OP)
        self.parse_expression()
        self.match(RPAREN)
        self.parse_block()
    
    # ==================
    # FUNCTIONS & CLASSES
    # ==================
    
    def parse_function_def(self):
        """<FunctionDef> ::= FUNCTION ID LPAREN <Params> RPAREN <Block>"""
        self.match(FUNCTION)
        self.match(ID)
        self.match(LPAREN)
        self.parse_params()
        self.match(RPAREN)
        self.parse_block()
    
    def parse_params(self):
        """<Params> ::= ε | <ParamList>"""
        if self.peek() == ID:
            self.parse_param_list()
        # else: epsilon production
    
    def parse_param_list(self):
        """<ParamList> ::= ID | ID COMMA <ParamList>"""
        self.match(ID)
        if self.peek() == COMMA:
            self.match(COMMA)
            self.parse_param_list()
    
    def parse_class_def(self):
        """<ClassDef> ::= CLASS ID LBRACE <ClassBody> RBRACE"""
        self.match(CLASS)
        self.match(ID)
        self.match(LBRACE)
        self.parse_class_body()
        self.match(RBRACE)
    
    def parse_class_body(self):
        """<ClassBody> ::= <MemberList>"""
        self.parse_member_list()
    
    def parse_member_list(self):
        """<MemberList> ::= <Member> <MemberList> | ε"""
        while self.peek() in [VAR, FUNCTION]:
            self.parse_member()
        # else: epsilon production
    
    def parse_member(self):
        """<Member> ::= <Declaration> | <FunctionDef>"""
        if self.peek() == VAR:
            self.parse_declaration()
        elif self.peek() == FUNCTION:
            self.parse_function_def()
    
    def parse_return_stmt(self):
        """<ReturnStmt> ::= RETURN <Expression> SEMICOLON"""
        self.match(RETURN)
        self.parse_expression()
        self.match(SEMICOLON)
    
    # ==================
    # EXCEPTION HANDLING
    # ==================
    
    def parse_try_catch(self):
        """<TryCatch> ::= TRY <Block> CATCH LPAREN ID RPAREN <Block>"""
        self.match(TRY)
        self.parse_block()
        self.match(CATCH)
        self.match(LPAREN)
        self.match(ID)
        self.match(RPAREN)
        self.parse_block()
    
    # ==================
    # I/O
    # ==================
    
    def parse_print_stmt(self):
        """<PrintStmt> ::= PRINT LPAREN <Expression> RPAREN SEMICOLON"""
        self.match(PRINT)
        self.match(LPAREN)
        self.parse_expression()
        self.match(RPAREN)
        self.match(SEMICOLON)
    
    # ==================
    # EXPRESSIONS & CONDITIONS
    # ==================
    
    def parse_condition(self):
        """<Condition> ::= <Expression> REL_OP <Expression> | 
                          NOT_OP LPAREN <Condition> RPAREN |
                          <Condition> AND_OP <Condition> |
                          <Condition> OR_OP <Condition>"""

        if self.peek() == NOT_OP:
            self.match(NOT_OP)
            self.match(LPAREN)
            self.parse_condition()
            self.match(RPAREN)
        else:
            self.parse_expression()
            if self.peek() == REL_OP:
                self.match(REL_OP)
                self.parse_expression()

    
    def parse_expression(self):
        """<Expression> ::= <Term> <ExprTail>"""
        self.parse_term()
        self.parse_expr_tail()
    
    def parse_expr_tail(self):
        """<ExprTail> ::= PLUS_OP <Term> <ExprTail> | 
                         MINUS_OP <Term> <ExprTail> | 
                         MODULO_OP <Term> <ExprTail> | ε"""
        if self.peek() in [PLUS_OP, MINUS_OP, MODULO_OP]:
            op = self.peek()
            self.match(op)
            self.parse_term()
            self.parse_expr_tail() 
        # else: epsilon production
    
    def parse_term(self):
        """<Term> ::= <Factor> <TermTail>"""
        self.parse_factor()
        self.parse_term_tail()
    
    def parse_term_tail(self):
        """<TermTail> ::= TIMES_OP <Factor> <TermTail> | 
                         DIVIDE_OP <Factor> <TermTail> |
                         POWER_OP <Factor> <TermTail> | ε"""
        if self.peek() in [TIMES_OP, DIVIDE_OP, POWER_OP]:
            op = self.peek()
            self.match(op)
            self.parse_factor()
            self.parse_term_tail()  
        # else: epsilon production
    
    def parse_factor(self):
        """<Factor> ::= ID | NUM_LITERAL | FLOAT_LITERAL | STRING_LITERAL | 
                       BOOL_LITERAL | NULL_LITERAL | <FunctionCall> | 
                       <ObjectAccess> | LPAREN <Expression> RPAREN |
                       LBRACKET <ArrayElems> RBRACKET"""
        token_type = self.peek()
        
        if token_type == ID:
            self.match(ID)
           
            if self.peek() == LPAREN:
                pass
            elif self.peek() == DOT:
                self.match(DOT)
                self.match(ID)
        elif token_type == NUM_LITERAL:
            self.match(NUM_LITERAL)
        elif token_type == FLOAT_LITERAL:
            self.match(FLOAT_LITERAL)
        elif token_type == STRING_LITERAL:
            self.match(STRING_LITERAL)
        elif token_type == BOOL_LITERAL:
            self.match(BOOL_LITERAL)
        elif token_type == NULL_LITERAL:
            self.match(NULL_LITERAL)
        elif token_type == LPAREN:
            self.match(LPAREN)
            self.parse_expression()
            self.match(RPAREN)
        elif token_type == LBRACKET:
            self.match(LBRACKET)
            self.parse_array_elems()
            self.match(RBRACKET)
        else:
            self.error(f"Unexpected token in factor: {token_type}")
    
    def parse_array_elems(self):
        """<ArrayElems> ::= ε | <ExprList>"""
        if self.peek() != RBRACKET:
            self.parse_expr_list()
        # else: epsilon production
    
    def parse_expr_list(self):
        """<ExprList> ::= <Expression> | <Expression> COMMA <ExprList>"""
        self.parse_expression()
        if self.peek() == COMMA:
            self.match(COMMA)
            self.parse_expr_list()


# ====================
# EXAMPLE USAGE
# ====================

if __name__ == "__main__":
    # Example 1: Variable Declaration
    tokens1 = [
        Token(VAR, 'var'),
        Token(NUMERO_TYPE, 'numero'),
        Token(ID, 'age'),
        Token(ASSIGN_OP, '='),
        Token(NUM_LITERAL, '25'),
        Token(SEMICOLON, ';'),
        Token(EOF, '')
    ]
    
    # Example 2: Arithmetic Expression (UPDATED)
    # Code: result = (x plus y) times z minus 10;
    tokens2 = [
        Token(ID, 'result'),
        Token(ASSIGN_OP, '='),
        Token(LPAREN, '('),
        Token(ID, 'x'),
        Token(PLUS_OP, 'plus'),
        Token(ID, 'y'),
        Token(RPAREN, ')'),
        Token(TIMES_OP, 'times'),
        Token(ID, 'z'),
        Token(MINUS_OP, 'minus'),
        Token(NUM_LITERAL, '10'),
        Token(SEMICOLON, ';'),
        Token(EOF, '')
    ]
    
    # Example 3: Conditional Statement
    tokens3 = [
        Token(IF, 'kung'),
        Token(LPAREN, '('),
        Token(ID, 'score'),
        Token(REL_OP, '>='),
        Token(NUM_LITERAL, '75'),
        Token(RPAREN, ')'),
        Token(LBRACE, '{'),
        Token(PRINT, 'print'),
        Token(LPAREN, '('),
        Token(STRING_LITERAL, '"Pasado!"'),
        Token(RPAREN, ')'),
        Token(SEMICOLON, ';'),
        Token(RBRACE, '}'),
        Token(EOF, '')
    ]
    
    # Test Example 1
    print("=" * 50)
    print("Testing Example 1: Variable Declaration")
    print("=" * 50)
    parser1 = WalaLangParser(tokens1)
    try:
        parser1.parse()
        print("✓ Parse successful!\n")
    except SyntaxError as e:
        print(f"✗ Parse failed: {e}\n")
    
    # Test Example 2
    print("=" * 50)
    print("Testing Example 2: Arithmetic Expression")
    print("Code: result = (x plus y) times z minus 10;")
    print("=" * 50)
    parser2 = WalaLangParser(tokens2)
    try:
        parser2.parse()
        print("✓ Parse successful!\n")
    except SyntaxError as e:
        print(f"✗ Parse failed: {e}\n")
    
    # Test Example 3
    print("=" * 50)
    print("Testing Example 3: Conditional Statement")
    print("=" * 50)
    parser3 = WalaLangParser(tokens3)
    try:
        parser3.parse()
        print("✓ Parse successful!\n")
    except SyntaxError as e:
        print(f"✗ Parse failed: {e}\n")


    #######################################################################
    # ADDITIONAL TESTS
    #######################################################################
    
    # Test 4: While loop
    # Code: habang (x < 10) { x = x plus 1; }
    tokens4 = [
        Token(WHILE, 'habang'),
        Token(LPAREN, '('),
        Token(ID, 'x'),
        Token(REL_OP, '<'),
        Token(NUM_LITERAL, '10'),
        Token(RPAREN, ')'),
        Token(LBRACE, '{'),
        Token(ID, 'x'),
        Token(ASSIGN_OP, '='),
        Token(ID, 'x'),
        Token(PLUS_OP, 'plus'),
        Token(NUM_LITERAL, '1'),
        Token(SEMICOLON, ';'),
        Token(RBRACE, '}'),
        Token(EOF, '')
    ]

    print("=" * 50)
    print("Testing Example 4: While Loop")
    print("Code: habang (x < 10) { x = x plus 1; }")
    print("=" * 50)
    parser4 = WalaLangParser(tokens4)
    try:
        parser4.parse()
        print("✓ Parse successful!\n")
    except SyntaxError as e:
        print(f"✗ Parse failed: {e}\n")


    #####################################
    # ERROR DETECTION TEST
    #####################################
    
    # Test: Invalid code - Missing semicolon
    print("=" * 50)
    print("Testing Error Detection: Missing Semicolon")
    print("Code: var numero age = 25  (missing ;)")
    print("=" * 50)
    
    invalid_tokens = [
        Token(VAR, 'var'),
        Token(NUMERO_TYPE, 'numero'),
        Token(ID, 'age'),
        Token(ASSIGN_OP, '='),
        Token(NUM_LITERAL, '25'),
        # Token(SEMICOLON, ';'),  ← Missing!
        Token(EOF, '')
    ]

    parser_invalid = WalaLangParser(invalid_tokens)
    try:
        parser_invalid.parse()
        print("✗ Error detection failed - should have caught missing semicolon\n")
    except SyntaxError as e:
        print("✓ Error successfully caught!")
        print(f"   {str(e).split('Current token')[0].strip()}\n")
