import unittest

from main import ExpressionError, asset_path, evaluate_expression, format_result


class EvaluateExpressionTests(unittest.TestCase):
	def test_asset_paths_exist_independently_of_working_directory(self):
		for filename in ('calculator.ico', '0.png', '1.png', 'mul.png'):
			self.assertTrue(asset_path(filename).is_file())

	def test_addition(self):
		self.assertEqual(evaluate_expression('2 + 3'), 5)

	def test_subtraction_and_multiplication(self):
		self.assertEqual(evaluate_expression('4 - 2 * 3'), -2)

	def test_division(self):
		self.assertEqual(evaluate_expression('9 / 2'), 4.5)

	def test_unary_sign(self):
		self.assertEqual(evaluate_expression('-5 + +2'), -3)

	def test_rejects_python_execution(self):
		with self.assertRaises(ExpressionError):
			evaluate_expression('__import__("os").getcwd()')

	def test_rejects_unsupported_operations(self):
		with self.assertRaises(ExpressionError):
			evaluate_expression('2 ** 3')

	def test_rejects_division_by_zero(self):
		with self.assertRaises(ExpressionError):
			evaluate_expression('1 / 0')

	def test_rejects_malformed_expression(self):
		with self.assertRaises(ExpressionError):
			evaluate_expression('2 +')

	def test_decimal_expression(self):
		self.assertEqual(evaluate_expression('1.5 + 2.25'), 3.75)

	def test_formats_long_fraction_without_binary_noise(self):
		self.assertEqual(format_result(1 / 3), '0.333333333333')

	def test_formats_zero_and_integers(self):
		self.assertEqual(format_result(0.0), '0')
		self.assertEqual(format_result(12), '12')


if __name__ == '__main__':
	unittest.main()
