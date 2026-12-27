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

    stream >> product_price;
    stream >> extra;

    std::cout << "Product price: " << product_price << std::endl;
    std::cout << "extra: " << extra << std::endl;
    return 0;
}

