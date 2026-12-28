# include <iostream>
# include <sstream>
int main ()
{
    std::string text = "apple72.50";

    std::istringstream stream(text);

    double number;
    char first;
    char second;

    stream >> number;
    stream >> first;
    stream >> second;

    std::cout << number << std::endl;
    std::cout << first << std::endl;
    std::cout << second << std::endl;

}
