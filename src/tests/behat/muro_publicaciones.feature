@local @local_chuspasocial
Feature: Publications on the general wall and on course walls
  In order to share information in the right place
  As a student or a teacher
  I need to publish on the general wall and on my course walls, and not access walls of courses I am not enrolled in

  Background:
    Given the following "users" exist:
      | username | firstname | lastname | email                |
      | student1 | Student   | One      | student1@example.com |
      | student2 | Student   | Two      | student2@example.com |
      | teacher1 | Teacher   | One      | teacher1@example.com |
    And the following "courses" exist:
      | fullname | shortname | category |
      | Curso 1  | CURSO1    | 0        |
      | Curso 2  | CURSO2    | 0        |
    And the following "course enrolments" exist:
      | user     | course | role           |
      | student1 | CURSO1 | student        |
      | teacher1 | CURSO1 | editingteacher |
      | student2 | CURSO2 | student        |
    And the following "permission overrides" exist:
      | capability              | permission | role    | contextlevel | reference |
      | local/chuspasocial:post | Allow      | student | Course       | CURSO1    |
      | local/chuspasocial:post | Allow      | student | Course       | CURSO2    |

  @javascript
  Scenario: A student publishes on the general wall and another user can see it
    Given I log in as "student1"
    And I visit "/local/chuspasocial/index.php"
    When I set the field "Post content" to "Publicacion para el muro general"
    And I press "Publish"
    Then I should see "Publicacion para el muro general"
    And I log out
    And I log in as "student2"
    And I visit "/local/chuspasocial/index.php"
    And I should see "Publicacion para el muro general"

  @javascript
  Scenario: A post on a course wall is visible to the enrolled users of that course
    Given I log in as "student1"
    And I am on "Curso 1" course homepage
    And I follow "Wall"
    When I set the field "Post content" to "Publicacion solo para Curso 1"
    And I press "Publish"
    Then I should see "Publicacion solo para Curso 1"
    And I log out
    And I log in as "teacher1"
    And I am on "Curso 1" course homepage
    And I follow "Wall"
    And I should see "Publicacion solo para Curso 1"

  @javascript
  Scenario: A user who is not enrolled in a course cannot access its wall
    Given I log in as "student1"
    And I am on "Curso 1" course homepage
    And I follow "Wall"
    And I set the field "Post content" to "Publicacion solo para Curso 1"
    And I press "Publish"
    And I should see "Publicacion solo para Curso 1"
    And I log out
    When I am on the "Curso 1" "course" page logged in as "student2"
    Then I should see "You cannot enrol yourself in this course"
    And I should not see "Wall"
    And I should not see "Publicacion solo para Curso 1"
    And I should not see "Post content"

  Scenario: A user who is not enrolled in a course cannot open its wall page directly
    # The Wall link points to course.php?id=<course id> and is shown on every course page. A user
    # with no enrolment cannot normally reach a course page, so the account gets a role assignment
    # in Curso 1 (not an enrolment) that lets it see the course. Following the link reaches
    # course.php directly without hardcoding the course id.
    Given the following "users" exist:
      | username | firstname | lastname | email                |
      | visitor1 | Visitor   | One      | visitor1@example.com |
    And the following "role assigns" exist:
      | user     | role    | contextlevel | reference |
      | visitor1 | manager | Course       | CURSO1    |
    And I log in as "visitor1"
    And I am on "Curso 1" course homepage
    When I follow "Wall"
    Then I should see "More information about this error"
    And I should not see "Post content"

  @javascript
  Scenario: A post on one course wall is not shown on the wall of another course
    Given I log in as "student1"
    And I am on "Curso 1" course homepage
    And I follow "Wall"
    And I set the field "Post content" to "Publicacion aislada de Curso 1"
    And I press "Publish"
    And I should see "Publicacion aislada de Curso 1"
    And I log out
    When I log in as "student2"
    And I am on "Curso 2" course homepage
    And I follow "Wall"
    Then I should not see "Publicacion aislada de Curso 1"
