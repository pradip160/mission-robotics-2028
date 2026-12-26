# include <iostream>

int main()
{
    int int_data;
    std::cout << "int_data: ";
    std::cin >>  int_data; 

    double double_data;
    std::cout << "double_data: ";
    std::cin >> double_data;

    float float_data;
    std::cout << "float_data: ";
    std::cin >> float_data;

    bool bool_data;
    std::cout << "Bool_data: ";
    std::cin >> bool_data;

    long long long_data;
    std::cout << "long data: ";
    std ::cin >> long_data;

    char char_data;
    std::cout << "char_data: ";
    std::cin >> char_data;

    std::cout << "------Data types-------" << std::endl;

    std::cout << sizeof(int_data) << std::endl;
    std::cout << sizeof(double_data) << std::endl;
    std::cout << sizeof(float_data) << std::endl;
    std::cout << sizeof(bool_data) << std::endl;
    std::cout << sizeof(long_data) << std::endl;
    std::cout << sizeof(char_data) << std::endl;

    return 0;
}
