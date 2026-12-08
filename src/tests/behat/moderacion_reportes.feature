
@local @local_chuspasocial
Feature: Report and moderate wall publications
  In order to keep the social wall appropriate
  As a student and a moderator
  I need to report publications and allow moderators to hide them

  Background:
    Given the following "users" exist:
      | username | firstname | lastname | email                |
      | student1 | Student   | One      | student1@example.com |

    And the following "courses" exist:
      | fullname      | shortname |
      | Social course | social1   |

    And the following "course enrolments" exist:
      | user     | course  | role    |
      | student1 | social1 | student |

  @javascript
  Scenario: A student reports a publication
    Given I log in as "student1"
    And I visit "/local/chuspasocial/index.php"
    And I set the field "Post content" to "Publication reported by student"
    And I press "Publish"
    And I should see "Publication reported by student"
    When I press "Report content"
    And I set the field "Report reason" to "Publication reported by student"
    And I press "Report"
    And I log out
    And I log in as "admin"
    When I visit "/local/chuspasocial/moderation.php"
    Then I should see "Publication reported by student"

  Scenario: A student cannot access the moderation page
    Given I log in as "student1"
    When I visit "/local/chuspasocial/moderation.php"
    Then I should see "Sorry, but you do not currently have permissions to do that"

  @javascript
  Scenario: The administrator hides a reported publication
    Given I log in as "student1"
    And I visit "/local/chuspasocial/index.php"
    And I set the field "Post content" to "Publication to hide by moderator"
    And I press "Publish"
    And I should see "Publication to hide by moderator"
    When I press "Report content"
    And I set the field "Report reason" to "Publication to hide by moderator"
    And I press "Report"
    And I log out
    And I log in as "admin"
    And I visit "/local/chuspasocial/moderation.php"
    And I should see "Publication to hide by moderator"
    When I press "Hide content"
    And I log out
    And I log in as "student1"
    When I visit "/local/chuspasocial/index.php"
    Then I should not see "Publication to hide by moderator"