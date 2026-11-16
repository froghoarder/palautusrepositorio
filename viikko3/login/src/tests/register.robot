*** Settings ***
Resource  resource.robot
Suite Setup     Open And Configure Browser
Suite Teardown  Close Browser
Test Setup      Reset Application Create User And Go To Register Page

*** Test Cases ***

Register With Valid Username And Password
    Set Username  kalle2
    Set Password  kalle1234
    Click  button >> text=Register
    Registration Should Succeed

Register With Too Short Username And Valid Password
    Set Username  k
    Set Password  kalle1234
    Click  button >> text=Register
    Registration Should Fail With Message  Username and password are required

Register With Valid Username And Too Short Password
    Set Username  kalle23
    Set Password  k
    Click  button >> text=Register
    Registration Should Fail With Message  Username and password are required

Register With Username That Is Already In Use
    Set Username  kalle
    Set Password  kalle123
    Click  button >> text=Register
    Registration Should Fail With Message  already exists

*** Keywords ***

Registration Should Succeed
    Welcome Page Should Be Open

Registration Should Fail With Message
    [Arguments]  ${message}
    Register Page Should Be Open
    Get Text  body  *=  ${message}

Set Username
    [Arguments]  ${username}
    Fill Text  id=username  ${username}

Set Password
    [Arguments]  ${password}
    Fill Secret  id=password  $password

Reset Application Create User And Go To Register Page
    Reset Application
    Create User  kalle  kalle123
    Go To Register Page