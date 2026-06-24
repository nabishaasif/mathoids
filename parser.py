class ExpressionParser:
    def __init__(self):
        self.precedence = {'+': 1, '-': 1, '*': 2, '/': 2}

    def tokenize(self, expr):
        tokens = []
        i = 0
        while i < len(expr):
            if expr[i].isdigit():
                num = ""
                while i < len(expr) and expr[i].isdigit():
                    num += expr[i]
                    i += 1
                tokens.append(num)
            else:
                tokens.append(expr[i])
                i += 1
        return tokens

    def to_postfix(self, tokens):
        output, stack = [], []
        for tok in tokens:
            if tok.lstrip('-').isdigit():
                output.append(tok)
            elif tok in self.precedence:
                while (stack and stack[-1] in self.precedence and
                       self.precedence[stack[-1]] >= self.precedence[tok]):
                    output.append(stack.pop())
                stack.append(tok)
            elif tok == '(':
                stack.append(tok)
            elif tok == ')':
                while stack and stack[-1] != '(':
                    output.append(stack.pop())
                if stack:
                    stack.pop()
        while stack:
            output.append(stack.pop())
        return output

    def evaluate(self, expr):
        tokens  = self.tokenize(expr)
        postfix = self.to_postfix(tokens)
        stack   = []
        for tok in postfix:
            if tok.lstrip('-').isdigit():
                stack.append(int(tok))
            else:
                b, a = stack.pop(), stack.pop()
                if tok == '+': stack.append(a + b)
                elif tok == '-': stack.append(a - b)
                elif tok == '*': stack.append(a * b)
                elif tok == '/': stack.append(a // b)
        return stack[0]