-- Starts fresh: deletes any existing climbing_club database, then rebuilds it.
DROP DATABASE IF EXISTS climbing_club;
CREATE DATABASE climbing_club;
USE climbing_club;

CREATE TABLE IF NOT EXISTS Members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    sjsu_id CHAR(9) UNIQUE NOT NULL,
    discord_name VARCHAR(50) UNIQUE,
    school_year ENUM('Freshman', 'Sophomore', 'Junior', 'Senior', 'Graduate', 'Other') NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    join_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS Events (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_name VARCHAR(100) NOT NULL,
    event_date DATETIME NOT NULL,
    location VARCHAR(100) NOT NULL,
    description TEXT,
    Price DECIMAL(3, 2) NOT NULL,
    image_path VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS Officers (
    officer_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    position ENUM('President', 'Vice President', 'Treasurer', 'Events Team', 'Marketing Team') NOT NULL,
    image_path VARCHAR(255),
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Routesetters (
    routesetter_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    routesetting_name VARCHAR(100) NOT NULL,
    image_path VARCHAR(255),
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Climbs (
    climb_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    grade VARCHAR(10),
    begin_date DATE,
    end_date DATE,
    x_position DECIMAL(5, 2) NOT NULL,
    y_position DECIMAL(5, 2) NOT NULL,
    color CHAR(7)
);

CREATE TABLE IF NOT EXISTS RoutesetterSetsClimb (
    routesetter_id INT NOT NULL,
    climb_id INT NOT NULL,
    PRIMARY KEY (routesetter_id, climb_id),
    FOREIGN KEY (routesetter_id) REFERENCES Routesetters(routesetter_id) ON DELETE CASCADE,
    FOREIGN KEY (climb_id) REFERENCES Climbs(climb_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Ascents (
    member_id INT NOT NULL,
    climb_id INT NOT NULL,
    ascent_date DATE NOT NULL,
    ascent_grade VARCHAR(10) NOT NULL,
    PRIMARY KEY (member_id, climb_id),
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE,
    FOREIGN KEY (climb_id) REFERENCES Climbs(climb_id) ON DELETE CASCADE
);
