# Spec Delta

## MODIFIED Requirements

### Requirement: Menus and footer

Pages SHALL provide the top menu (opened by the ⋮ button) and the shared footer with Activities, Info and About links and a Google Translate widget. On the Tasks page the menu SHALL list the page actions ("Play lines", "Settings", "Help") first and the site sections after a divider; other pages keep their order.

#### Scenario: Open top menu
- **WHEN** the ⋮ button is clicked
- **THEN** the top menu panel opens

#### Scenario: Tasks page grouping
- **WHEN** the menu is opened on the Tasks page
- **THEN** "Play lines", "Settings" and "Help" come first, then a divider, then "Home" through "Resources"
