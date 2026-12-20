*** Settings ***
Library    WebGameLibrary
Library    Collections

Suite Setup       Start Server
Suite Teardown    Stop Server


*** Test Cases ***
Web page opens and contains game setup
    ${status}    ${html}=    Get Page    /
    Should Be Equal As Integers    ${status}    200
    Should Contain    ${html}    Kivi, paperi
    Should Contain    ${html}    Kasvotusten
    Should Contain    ${html}    Tietokonetta vastaan
    Should Contain    ${html}    Muistavaa tekoälyä vastaan

Battle display exists in the web interface
    ${status}    ${html}=    Get Page    /
    Should Be Equal As Integers    ${status}    200
    Should Contain    ${html}    id="battle-stage"
    Should Contain    ${html}    player-two-ready-button

All game modes can create a game
    FOR    ${mode}    IN    players    computer    smart-computer
        ${status}    ${game}=    Create Game    ${mode}
        Should Be Equal As Integers    ${status}    201
        Should Be Equal    ${game}[mode]    ${mode}
        Dictionary Should Contain Key    ${game}    id
        ${score_status}    ${deleted}=    Delete Game    ${game}[id]
        Should Be Equal As Integers    ${score_status}    200
    END

Local multiplayer round scores the first player win
    ${status}    ${game}=    Create Game    players
    Should Be Equal As Integers    ${status}    201

    ${round_status}    ${round}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${round_status}    200
    Should Be Equal    ${round}[outcome]    first
    Should Be Equal As Integers    ${round}[score][ekan_pisteet]    1
    Should Be Equal As Integers    ${round}[score][tokan_pisteet]    0

Invalid first move does not change the score
    ${status}    ${game}=    Create Game    players
    Should Be Equal As Integers    ${status}    201

    ${round_status}    ${error}=    Play Round    ${game}[id]    invalid    k
    Should Be Equal As Integers    ${round_status}    400
    Should Contain    ${error}[error]    Virheellinen ensimmäisen pelaajan siirto

Invalid second move does not change the score
    ${status}    ${game}=    Create Game    players
    Should Be Equal As Integers    ${status}    201

    ${round_status}    ${error}=    Play Round    ${game}[id]    k    invalid
    Should Be Equal As Integers    ${round_status}    400
    Should Contain    ${error}[error]    Virheellinen toisen pelaajan siirto

Computer opponent returns a valid move
    ${status}    ${game}=    Create Game    computer
    Should Be Equal As Integers    ${status}    201

    ${round_status}    ${round}=    Play Round    ${game}[id]    k
    Should Be Equal As Integers    ${round_status}    200
    Should Be True    "${round}[opponent_move]" in ("k", "p", "s")
