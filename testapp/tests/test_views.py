import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
from rest_framework.exceptions import ErrorDetail
from django.test import override_settings


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user) # Authenticate user for tests
        self.calculation_list_url = reverse('calculation-list')

    def test_get_endpoint(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        response = self.client.get(self.calculation_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_endpoint_add_positive(self):
        data = {'num1': 1.5, 'num2': 2.5, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 4.0)

    def test_post_endpoint_add_positive_negative(self):
        data = {'num1': 5.0, 'num2': -2.5, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.5)

    def test_post_endpoint_add_invalid_input(self):
        data = {'num1': 3.14, 'num2': 'abc', 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_add_exceeds_precision(self):
        data = {'num1': 1.1234567890123456789, 'num2': 2.2, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_subtract_positive(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_endpoint_subtract_negative(self):
        data = {'num1': -10.5, 'num2': -5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.3)

    def test_post_endpoint_subtract_invalid_operand1(self):
        data = {'num1': 'abc', 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_subtract_null_operand2(self):
        data = {'num1': 10.5, 'num2': None, 'operation': 'subtract'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_endpoint_multiply_positive(self):
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiply_positive_negative(self):
        data = {'num1': 2.5, 'num2': -4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -10.0)

    def test_post_endpoint_multiply_invalid_operand(self):
        data = {'num1': 2.5, 'num2': 'abc', 'operation': 'multiply'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_multiply_overflow(self):
        data = {'num1': 1.0e308, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) # Expect 400 due to serializer validation
        self.assertIn('non_field_errors', response.data) # Check for error message


    def test_post_endpoint_divide_positive(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_negative_positive(self):
        data = {'num1': -10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

    def test_post_endpoint_divide_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)


    def test_post_endpoint_divide_invalid_numerator(self):
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)


    def test_persist_calculation_result(self):
        data = {'num1': 5.0, 'num2': 3.0, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        calculation = Calculation.objects.latest('timestamp')  # Get the last created calculation
        self.assertEqual(calculation.result, 8.0)


    def test_retrieve_last_calculation_result(self):
        Calculation.objects.create(num1=10.0, num2=2.0, operation='divide', result=5.0)

        response = self.client.get(self.calculation_list_url)  #Assuming GET returns all calculations

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['result'], 5.0)


    def test_reject_calculation_with_invalid_input(self):
        data = {'num1': 'invalid', 'num2': 2.0, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Calculation.objects.count(), 0)

    @override_settings(DEBUG=True) #Important to see exception messages
    def test_handle_database_failure(self):
        from unittest.mock import patch
        with patch('testapp.models.Calculation.save') as mock_save:
            mock_save.side_effect = Exception("Simulated database error")
            data = {'num1': 5.0, 'num2': 3.0, 'operation': 'add'}
            response = self.client.post(self.calculation_list_url, data, format='json')

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) #Or 500? Depends on exception handling in your views
            self.assertIn('non_field_errors', response.data)
            self.assertEqual(Calculation.objects.count(), 0)


    def test_post_endpoint_add_performance(self):
        start_time = time.time()
        data = {'num1': 10, 'num2': 20, 'operation': 'add'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertLess(end_time - start_time, 1) #Check response time < 1 second
        self.assertEqual(response.data['result'], 30.0)

    def test_post_endpoint_multiply_performance(self):
        start_time = time.time()
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertLess(end_time - start_time, 1)
        self.assertEqual(response.data['result'], 10.0)


    def test_post_endpoint_divide_by_zero_performance(self):
        start_time = time.time()
        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertLess(end_time - start_time, 1)
        self.assertIn('non_field_errors', response.data) # Check for error message



    def test_post_endpoint_large_numbers_performance(self):
        data = {'num1': 10e100, 'num2': 20, 'operation': 'add'}

        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)