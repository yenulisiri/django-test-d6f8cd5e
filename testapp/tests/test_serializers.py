from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 15.0)

    def test_serializer_invalid_data_non_numeric(self):
        data = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_invalid_data_divide_by_zero(self):
        data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_validation_num1_not_number(self):
        data = {
            'num1': 'not a number',
            'num2': 5.0,
            'operation': 'add',
        }
        serializer = CalculationSerializer(data=data)
        with self.assertRaises(ValidationError) as context:
            serializer.validate(data)
        self.assertEqual(str(context.exception), "{'num1': ['num1 must be a number.']}")

    def test_serializer_validation_num2_not_number(self):
        data = {
            'num1': 5.0,
            'num2': 'not a number',
            'operation': 'add',
        }
        serializer = CalculationSerializer(data=data)
        with self.assertRaises(ValidationError) as context:
            serializer.validate(data)
        self.assertEqual(str(context.exception), "{'num2': ['num2 must be a number.']}")