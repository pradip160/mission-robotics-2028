# include <iostream>
# include <limits> 

std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');

int main()
{
    int countdown; 
    std::cout <<"Enter positive integer: ";
    std::cin >> countdown;
    
    
    while (countdown <= 0)
    {
        std::cout << "Invalid input , Try again" << std::endl;
        std::cout << "Enter positive integer: ";
        std::cin >> countdown;

    }
    while (countdown >= 0)
    { 
        std::cout << countdown << std::endl;
        countdown--;
    }
    std::cout <<"Robot ready ! "<< std::endl;
    return 0;
}
