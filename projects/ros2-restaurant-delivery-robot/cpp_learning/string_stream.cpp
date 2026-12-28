# include <iostream> 
# include <sstream>
int main()
{

    std::string price;
    std::cout << "Enter the product price: ";
    std::getline(std::cin, price);

    std::istringstream stream(price);

    double product_price;
    char extra;


    if (!(stream >> product_price))
    {
        std::cout <<"INVALD NUMBER" << std::endl;
    }
    else if (stream >> extra)
    {
        std::cout << "UNEXPECTED CHARACTERS" << std::endl;
        std::cout <<"Extra: " << extra << std::endl;
    }
    else
    {
        std::cout << "VALID NUMBER" << std::endl;
        std::cout << "Product price: " << product_price << std::endl;
    }

}
