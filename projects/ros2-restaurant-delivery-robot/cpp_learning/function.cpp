#include <iostream> 

double add(double a , double b)
{
    return a + b;
} 

int main()
{
    double number_one;
    std::cout << "Enter the first numbe:  ";
    std::cin >> number_one;


    double number_two;
    std::cout << "Enter the secound number: ";
    std::cin >>  number_two;

    double sum = add(number_one, number_two);

    std::cout << " Answer: " << sum  << std::endl;

return 0; 
} 
