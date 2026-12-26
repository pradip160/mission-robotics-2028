# include <iostream> 

int main()
{

    int battery_percentage;
    std::cout <<"Battery percentage : ";
    std::cin >> battery_percentage;


    bool carrying_food;
    std::cout <<"Carrying food : ";
    std::cin >> carrying_food;

    bool charger_available;
    std::cout <<"Charger available : ";
    std::cin >> charger_available ; 
    


    while ( battery_percentage < 0 || battery_percentage > 100)
    {
    std::cout <<"Invalid input Try again: ";
    std::cin >> battery_percentage;
    }
        if (battery_percentage <= 10)
        {
            std::cout << "CRITICAL ";
            if (carrying_food && charger_available) 
            {
                std::cout << "Abrupt  the mission and go to the charging station" << std::endl;
            }
            else if (carrying_food && !charger_available)
            {
                std::cout << "return to the saftey and contact the operator" << std::endl;
            }
            else if (!carrying_food && charger_available)
            {
                std::cout << "Go to the charging station" << std::endl;
            }
            else 
            {
             std::cout << " contact to the operator" << std::endl;
            }
        }
        else if (battery_percentage <= 25)
        {
            std::cout << "LOW BATTERY" << std::endl;

            if (carrying_food && charger_available)
            {
                std::cout << "Finish the order and go to the charging station" << std::endl;
            }
            else if (!carrying_food && charger_available)
            {
                std::cout << "Go to the charging station" << std::endl;
            }
            else if (carrying_food && ! charger_available)
            {
                std::cout << "finish this order and dont take the new order" << std::endl;
            }
            else 
            {
                std::cout << "contact the operator for the charger" << std::endl;
            }
        } 
        else if (battery_percentage <= 80)
        {
            std::cout <<"BATTERY NORMAL" << std::endl;

            if (carrying_food)
            {
                std::cout << " Finish the order and go back to the station for next" << std::endl;
            }
            else if (!carrying_food)
            {
                std::cout << "stay still and wait for the order" << std::endl;
            }
        }
        else if (battery_percentage <= 100)
        {
            std::cout << "HIGH" << std::endl;

            if (carrying_food)
            {
                std::cout << "Finish the order go to the station for next" << std::endl;
            }
            else if (!carrying_food)
            {
                std::cout << "wait for the next order" << std::endl;
            }

        }
    return 0;
}

