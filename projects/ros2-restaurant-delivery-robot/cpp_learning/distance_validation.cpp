#include <iostream> 
#include <limits>

constexpr double MIN_SENSOR_DISTANCE = 0.0;
constexpr double MAX_SENSOR_DISTANCE = 10.0;
constexpr double REQUIRED_CELERANCE = 0.30; 

bool is_valid_distance (double distance )
{
    return distance >= MIN_SENSOR_DISTANCE && distance <= MAX_SENSOR_DISTANCE;
}

bool has_required_celearance (double distance)
{
    return distance >= REQUIRED_CELERANCE;
}

int main()
{
    double distance;
    std::cout << "Enter the distance: ";
    std::cin >> distance;

    while (std::cin.fail())
    {
        std::cin.clear();
        std::cin.ignore(std::numeric_limits < std::streamsize >:: max(), '\n');

        std::cout <<"Enter the distance again: ";
        std::cin >> distance;
    }

    if (!is_valid_distance(distance))
    {
        std::cout << "invalid sensor data - stop" << std::endl;
    }
    else if (!has_required_celearance(distance))
    {
        std::cout << "Insufficient clerance - stop" << std::endl;
    }
    else
    {
        std::cout << "celerance sufficient and valid sensor data " << std::endl;
    }

    return 0;
    

}











 
