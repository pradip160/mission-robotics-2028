
# include <iostream>
# include <cmath>  
int main()
{
    double current_velocity;
    std::cout << " Enter current velocity: ";
    std::cin >> current_velocity;

    double acceleration;
    std::cout << " Enter acceleration: ";
    std::cin >> acceleration;

    double time_step;
    std::cout << " Enter time step: ";
    std::cin >> time_step; 

    double predicted_velocity = current_velocity + acceleration * time_step;
    double product = predicted_velocity * current_velocity;
    double updated_velocity = current_velocity;

    if (product <= 0)
    { 
        updated_velocity = 0; 
    }
    else
    {
        updated_velocity = predicted_velocity;
    }
    std::cout << " Current velocity = " << current_velocity << "m/s" << std::endl;
    std::cout << " Predicted velocity = " << predicted_velocity << "m/s" << std::endl;
    std::cout << " Product = " << product << "m/s"  <<std::endl;
    std::cout << " Updated velocity = " << updated_velocity << "m/s" <<std::endl;


    if  (updated_velocity > 0) 
    { 
        std::cout << "Updated Direction = FORWARD " << std::endl;
    }
    else if (updated_velocity < 0)
    {
        std::cout << "Updated Direction = BACKWARD" << std::endl;
    }
    else 
    {
        std::cout << "Updated Direction = STATIONARY" << std::endl;
    }


    double initial_speed = std::abs(current_velocity);
    double updated_speed = std::abs(updated_velocity);
    std::cout << " Initial speed = " << initial_speed << "m/s" << std::endl;
    std::cout << " Updated speed =" << updated_speed << "m/s" << std::endl;

    if (initial_speed == updated_speed)
    {
        std::cout << "Motion Behaviour = STOPPED" << std::endl;
    }

    else if (initial_speed < updated_speed) 
    {
        std::cout << "Motion Behaviour = SPEEDING UP" << std::endl;
    }
    else if (initial_speed > updated_speed) 
    {
        std::cout << "Motion Behaviour SLOWING DOWN" << std::endl;
    } 
    else 
    {
        std::cout << "Motion Behaviour = CONSTANT SPEED" << std::endl;
    }

    return 0;
}


 
