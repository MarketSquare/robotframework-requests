*** Settings ***
Library     RequestsLibrary


*** Test Cases ***
Test Cookies Passed In Request
    ${cookies}=    Create Dictionary    a=1 b=2
    Create Session    cookies-session    ${HTTP_LOCAL_SERVER}
    ${resp}=    GET On Session    cookies-session    /anything    cookies=${cookies}
    Should Be Equal As Strings    ${resp.json()}[headers][Cookie]    a=1 b=2

Test Default Cookies Passed In Session
    ${cookies}=    Create Dictionary    a=1 b=2
    Create Session    cookies-session    ${HTTP_LOCAL_SERVER}    cookies=${cookies}
    ${resp}=    GET On Session    cookies-session    /anything
    Should Be Equal As Strings    ${resp.json()}[headers][Cookie]    a=1 b=2

Test Default Cookies Passed In Session Override
    ${cookies}=    Create Dictionary    a=1 b=2
    ${override}=    Create Dictionary    a=3 b=4
    Create Session    cookies-session    ${HTTP_LOCAL_SERVER}    cookies=${cookies}
    ${resp}=    GET On Session    cookies-session    /anything    cookies=${override}
    Should Be Equal As Strings    ${resp.json()}[headers][Cookie]    a=3 b=4

Test Default Cookies Stay With Their Session
    ${english}=    Create Dictionary    lang=en
    ${french}=    Create Dictionary    lang=fr
    Create Session    first    ${HTTP_LOCAL_SERVER}    cookies=${english}
    Create Session    second    ${HTTP_LOCAL_SERVER}    cookies=${french}
    ${resp}=    GET On Session    first    /anything
    Should Be Equal As Strings    ${resp.json()}[headers][Cookie]    lang=en
    ${resp}=    GET On Session    second    /anything
    Should Be Equal As Strings    ${resp.json()}[headers][Cookie]    lang=fr

Test Sessionless Request Ignores Session Cookies
    ${cookies}=    Create Dictionary    lang=en
    Create Session    with-cookies    ${HTTP_LOCAL_SERVER}    cookies=${cookies}
    ${resp}=    GET    ${HTTP_LOCAL_SERVER}/anything
    Should Not Contain    ${resp.json()}[headers]    Cookie
