import ast
import math
import operator
from pathlib import Path
from tkinter import Button, END, Entry, Tk


BASE_DIR = Path(__file__).resolve().parent


def asset_path(filename):
	return BASE_DIR / filename


class ExpressionError(ValueError):
	pass


def evaluate_expression(expression):
	try:
		tree = ast.parse(expression, mode='eval')
	except (SyntaxError, TypeError, ValueError) as error:
		raise ExpressionError('Invalid expression') from error

	allowed_operators = {
		ast.Add: operator.add,
		ast.Sub: operator.sub,
		ast.Mult: operator.mul,
		ast.Div: operator.truediv,
		ast.UAdd: operator.pos,
		ast.USub: operator.neg,
	}

	def evaluate(node):
		if isinstance(node, ast.Expression):
			return evaluate(node.body)
		if isinstance(node, ast.Constant):
			if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
				return node.value
			raise ExpressionError('Invalid number')
		if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
			left = evaluate(node.left)
			right = evaluate(node.right)
			try:
				return allowed_operators[type(node.op)](left, right)
			except (ArithmeticError, OverflowError) as error:
				raise ExpressionError('Invalid calculation') from error
		if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
			operand = evaluate(node.operand)
			return allowed_operators[type(node.op)](operand)
		raise ExpressionError('Unsupported expression')

	return evaluate(tree)


def format_result(result):
	if isinstance(result, float):
		if not math.isfinite(result):
			raise ExpressionError('Invalid calculation')
		result = round(result, 12)
		if result == 0:
			return '0'
		return format(result, '.12g')
	if isinstance(result, int):
		return str(result)
	raise ExpressionError('Invalid calculation')


class Cal:
	def reset(self):
		self.value = ''
		self.result = '0'
		self.display.config(state='normal')
		self.display.delete(0, END)
		self.display.insert(END, '0')
		self.display.config(state='readonly')

	def clear(self):
		if self.value:
			self.value = self.value[:-1]
			if not self.value:
				self.value = '0'
		else:
			self.value = '0'
		self.display.config(state='normal')
		self.display.delete(0, END)
		self.display.insert(END, self.value)
		self.display.config(state='readonly')

	def btn_clk(self, token):
		if self.value == 'ERROR':
			self.value = ''

		operators = '+-*/'
		if token in operators:
			if not self.value:
				if token == '-':
					self.value = '-'
				return self.update_display()
			if self.value[-1] in operators:
				self.value = self.value[:-1] + token
			else:
				self.value += token
		elif token == '.':
			current_number = self.value
			for operator_token in operators:
				current_number = current_number.rsplit(operator_token, 1)[-1]
			if '.' in current_number:
				return
			if not self.value or self.value[-1] in operators:
				self.value += '0'
			self.value += '.'
		else:
			if token.isdigit():
				if self.value == '0':
					self.value = token
				elif self.value == '-0':
					self.value = '-' + token
				else:
					self.value += token
			else:
				return

		self.update_display()

	def update_display(self):
		self.display.config(state='normal')
		self.display.delete(0, END)
		self.display.insert(END, self.value or '0')
		self.display.config(state='readonly')

	def eql(self):
		try:
			expression = self.value
			if expression == '':
				raise ExpressionError('Invalid expression')
			self.result = evaluate_expression(expression)
			self.value = format_result(self.result)
			self.display.config(state='normal')
			self.display.delete(0, END)
			self.display.insert(END, self.value)
			self.display.config(state='readonly')
		except (ExpressionError, ValueError, OverflowError):
			self.display.config(state='normal')
			self.display.delete(0, END)
			self.display.insert(END, 'ERROR')
			self.display.config(state='readonly')
			self.value = 'ERROR'

	def handle_key(self, event):
		if event.keysym in ('Escape', 'Delete'):
			self.reset()
		elif event.keysym == 'BackSpace':
			self.clear()
		elif event.keysym == 'Return':
			self.eql()
		elif event.char in '0123456789+-*/.':
			self.btn_clk(event.char)
		return 'break'

	def __init__(self,root):
		self.root = root
		self.root.title('Calculator')
		try:
			self.root.iconbitmap(str(asset_path('calculator.ico')))
		except Exception:
			pass
		self.root.geometry('360x520')
		self.root.minsize(320, 480)
		self.root.configure(bg='#E8EEF5')
		self.result = '0'
		self.value = ''

		self.display = Entry(
			root,
			font=('Segoe UI', 30, 'bold'),
			justify='right',
			readonlybackground='#FFFFFF',
			relief='flat',
			borderwidth=0,
		)
		self.display.grid(row=0, column=0, columnspan=4, sticky='nsew', padx=16, pady=(16, 12), ipady=16)
		self.reset()

		for column in range(4):
			root.grid_columnconfigure(column, weight=1, uniform='button')
		for row in range(1, 6):
			root.grid_rowconfigure(row, weight=1)

		def button(text, row, column, command=None, color='#FFFFFF', foreground='#1F2937', columnspan=1):
			widget = Button(
				root,
				text=text,
				command=command,
				font=('Segoe UI', 16, 'bold'),
				bg=color,
				fg=foreground,
				activebackground='#DDE6F0',
				activeforeground=foreground,
				relief='flat',
				bd=0,
				cursor='hand2',
			)
			widget.grid(row=row, column=column, columnspan=columnspan, sticky='nsew', padx=5, pady=5)
			return widget

		operator_color = '#E3F2FD'
		button('AC', 1, 0, self.reset, '#DDE5EC')
		button('⌫', 1, 1, self.clear, '#DDE5EC')
		button('/', 1, 2, lambda: self.btn_clk('/'), operator_color)
		button('*', 1, 3, lambda: self.btn_clk('*'), operator_color)

		for number, position in zip(('7', '8', '9'), ((2, 0), (2, 1), (2, 2))):
			button(number, position[0], position[1], lambda n=number: self.btn_clk(n))
		button('-', 2, 3, lambda: self.btn_clk('-'), operator_color)

		for number, position in zip(('4', '5', '6'), ((3, 0), (3, 1), (3, 2))):
			button(number, position[0], position[1], lambda n=number: self.btn_clk(n))
		button('+', 3, 3, lambda: self.btn_clk('+'), operator_color)

		for number, position in zip(('1', '2', '3'), ((4, 0), (4, 1), (4, 2))):
			button(number, position[0], position[1], lambda n=number: self.btn_clk(n))
		button('=', 4, 3, self.eql, '#2563EB', '#FFFFFF')

		button('0', 5, 0, lambda: self.btn_clk('0'), columnspan=2)
		button('.', 5, 2, lambda: self.btn_clk('.'))
		button('C', 5, 3, self.clear, '#E3F2FD')

		self.root.bind('<Key>', self.handle_key)
		self.root.mainloop()

if __name__ == '__main__':
	root = Tk()
	startApp = Cal(root)