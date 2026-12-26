#include <iostream> 

bool is_valid_battery(int battery)
{   
    if (battery >= 0 && battery <= 100)
    {
        return true;
    } 
    else 
    {
        return false;
    }
}

int main () 
{
    int battery;
    std::cout << "Battery percentage: ";
    std::cin >> battery;

    if (is_valid_battery (battery))
    {
        std::cout << " Valid battery" << std::endl;
    }
    else
    {
        std::cout << " Invalid battery" << std::endl;
    }

    return 0;
} 

    










