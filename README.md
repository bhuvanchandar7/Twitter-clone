[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/KNZJqYpx)

# Overview
This project is a simplified Twitter clone that allows users to:
- Create an account and log in.
- Post tweets and replies.
- Follow/unfollow other users.
- View their profile and followers.
- Search for tweets and users.
- Manage favorite lists of tweets.
- View tweets from followed users in a paginated format.

The application is built using **Python** and **SQLite** for database management. All data processing is done in SQL to ensure efficiency and scalability.

## Source Code Quality

- Readability: The code is well-structured and easy to read, with meaningful variable and function names.
- SQL Processing: All data processing is done in SQL to ensure efficiency. The application layer only handles user input and output.
- Self-Documentation: The code is properly commented, with explanations for each class and method.

## Work Breakdown Strategy

- GitHub Project Board: We used GitHub's Project Board to track tasks and progress. The board was divided into columns such as "To Do," "In Progress," and "Done." Each task was represented as an issue and moved across the board as work progressed.
[Project Board](https://github.com/orgs/cmput291-w25/projects/6)

- Branching Strategy: Each team member worked on a separate branch for their assigned tasks. Branches were named descriptively (e.g., feature/user-auth, bugfix/UserManagement).

- Pull Requests: Once a task was completed, the team member created a pull request (PR) to merge their branch into the main branch. PRs were reviewed by at least one other team member to ensure code quality and consistency.

### Installation

1. **Clone the Repository**:
   Open your terminal or command prompt and run the following command to clone the repository:
   ```bash
   git clone https://github.com/cmput291-w25/w25-project1-notpetabyte.git
   ```
2. **Install Required Libraries**:
  Install the tabulate library using pip:
    ```bash
    pip install tabulate
    ```

### Running Application

1. **Start the application**:
    ```bash
    python twitter.py <database.db>
    ```

# Members and Breakdown
|       Student Name         |   CCID    |                                        Work                                       |   Hours   |
| -------------------------- | --------- | --------------------------------------------------------------------------------- | --------- |
| Roshan Banisetti           | banisett  | Implemented the database, authentication system, and favorite list functionality. |     6     |
| Bhuvana Chandar Veeravalli | bhuvanac  | Conducted debugging, and implemented tweet interaction, and viewing features.     |     6     |
| Tabrez Anwar               | tabrez1   | Developed tweet composition, and conducted final system integration, and testing. |     6     |
| Devesh Balaji Kotapally    | kotapall  | Implemented searching user and tweets, and user management functionality.         |     6     |

## Any Collaboration or Citations(or a line that says "You did not collaborate with anyone else")

We did not collaborate with anyone else.

