"""Mock data for FPL Draft Helper — used when FPL API is unreachable."""

def load_mock_data():
    return {
        "elements": [
            # GKP
            {"id": 1, "web_name": "Ederson", "name": "Ederson", "pos": 1, "team": 1, "price": 55, "ep": 120, "form": 7.5, "xG": 0.0, "xA": 0.2, "ict_index": 4.3, "availability": 1},
            {"id": 2, "web_name": "Alisson", "name": "Alisson", "pos": 1, "team": 2, "price": 55, "ep": 115, "form": 7.0, "xG": 0.0, "xA": 0.1, "ict_index": 4.0, "availability": 1},
            {"id": 3, "web_name": "Raya", "name": "David Raya", "pos": 1, "team": 3, "price": 45, "ep": 110, "form": 6.5, "xG": 0.0, "xA": 0.0, "ict_index": 3.5, "availability": 1},
            {"id": 4, "web_name": "Martinez", "name": "Emiliano Martinez", "pos": 1, "team": 4, "price": 45, "ep": 105, "form": 6.0, "xG": 0.0, "xA": 0.1, "ict_index": 3.3, "availability": 1},
            {"id": 5, "web_name": "Pickford", "name": "Jordan Pickford", "pos": 1, "team": 5, "price": 50, "ep": 100, "form": 5.5, "xG": 0.0, "xA": 0.0, "ict_index": 3.0, "availability": 1},
            # DEF
            {"id": 6, "web_name": "van Dijk", "name": "Virgil van Dijk", "pos": 2, "team": 2, "price": 65, "ep": 140, "form": 8.0, "xG": 3.0, "xA": 1.5, "ict_index": 12.0, "availability": 1},
            {"id": 7, "web_name": "Saliba", "name": "William Saliba", "pos": 2, "team": 3, "price": 55, "ep": 130, "form": 7.5, "xG": 2.0, "xA": 0.5, "ict_index": 10.0, "availability": 1},
            {"id": 8, "web_name": "Trippier", "name": "Kieran Trippier", "pos": 2, "team": 6, "price": 60, "ep": 125, "form": 7.0, "xG": 1.5, "xA": 4.0, "ict_index": 11.5, "availability": 1},
            {"id": 9, "web_name": "Dias", "name": "Ruben Dias", "pos": 2, "team": 1, "price": 60, "ep": 135, "form": 7.8, "xG": 2.5, "xA": 0.8, "ict_index": 10.8, "availability": 1},
            {"id": 10, "web_name": "Gvardiol", "name": "Josko Gvardiol", "pos": 2, "team": 1, "price": 55, "ep": 120, "form": 6.5, "xG": 1.8, "xA": 1.2, "ict_index": 9.0, "availability": 1},
            {"id": 11, "web_name": "Dalot", "name": "Diogo Dalot", "pos": 2, "team": 7, "price": 45, "ep": 110, "form": 5.8, "xG": 0.8, "xA": 2.0, "ict_index": 8.0, "availability": 1},
            {"id": 12, "web_name": "Romero", "name": "Cristian Romero", "pos": 2, "team": 8, "price": 50, "ep": 105, "form": 5.5, "xG": 1.0, "xA": 0.5, "ict_index": 7.5, "availability": 2},
            # MID
            {"id": 13, "web_name": "Salah", "name": "Mohamed Salah", "pos": 3, "team": 2, "price": 125, "ep": 230, "form": 9.2, "xG": 15.0, "xA": 10.0, "ict_index": 28.0, "availability": 1},
            {"id": 14, "web_name": "De Bruyne", "name": "Kevin De Bruyne", "pos": 3, "team": 1, "price": 105, "ep": 200, "form": 8.8, "xG": 8.0, "xA": 14.0, "ict_index": 25.0, "availability": 1},
            {"id": 15, "web_name": "Saka", "name": "Bukayo Saka", "pos": 3, "team": 3, "price": 100, "ep": 210, "form": 8.5, "xG": 10.0, "xA": 8.0, "ict_index": 24.0, "availability": 1},
            {"id": 16, "web_name": "Fernandes", "name": "Bruno Fernandes", "pos": 3, "team": 7, "price": 85, "ep": 180, "form": 7.8, "xG": 6.0, "xA": 10.0, "ict_index": 22.0, "availability": 1},
            {"id": 17, "web_name": "Palmer", "name": "Cole Palmer", "pos": 3, "team": 9, "price": 95, "ep": 195, "form": 8.2, "xG": 9.0, "xA": 7.0, "ict_index": 21.0, "availability": 1},
            {"id": 18, "web_name": "Foden", "name": "Phil Foden", "pos": 3, "team": 1, "price": 90, "ep": 170, "form": 7.5, "xG": 7.0, "xA": 8.0, "ict_index": 20.0, "availability": 1},
            {"id": 19, "web_name": "Son", "name": "Heung-Min Son", "pos": 3, "team": 8, "price": 95, "ep": 185, "form": 7.8, "xG": 8.0, "xA": 6.0, "ict_index": 19.0, "availability": 1},
            {"id": 20, "web_name": "Gordon", "name": "Anthony Gordon", "pos": 3, "team": 6, "price": 75, "ep": 150, "form": 6.8, "xG": 5.0, "xA": 5.0, "ict_index": 16.0, "availability": 1},
            {"id": 21, "web_name": "Maddison", "name": "James Maddison", "pos": 3, "team": 8, "price": 80, "ep": 155, "form": 6.5, "xG": 4.0, "xA": 8.0, "ict_index": 17.5, "availability": 1},
            {"id": 22, "web_name": "Odegaard", "name": "Martin Odegaard", "pos": 3, "team": 3, "price": 85, "ep": 175, "form": 7.2, "xG": 5.0, "xA": 9.0, "ict_index": 19.5, "availability": 1},
            # FWD
            {"id": 23, "web_name": "Haaland", "name": "Erling Haaland", "pos": 4, "team": 1, "price": 150, "ep": 260, "form": 9.8, "xG": 22.0, "xA": 5.0, "ict_index": 30.0, "availability": 1},
            {"id": 24, "web_name": "Isak", "name": "Alexander Isak", "pos": 4, "team": 6, "price": 90, "ep": 200, "form": 8.5, "xG": 14.0, "xA": 3.0, "ict_index": 22.0, "availability": 1},
            {"id": 25, "web_name": "Watkins", "name": "Ollie Watkins", "pos": 4, "team": 4, "price": 90, "ep": 190, "form": 8.0, "xG": 12.0, "xA": 4.0, "ict_index": 20.0, "availability": 1},
            {"id": 26, "web_name": "Jackson", "name": "Nicolas Jackson", "pos": 4, "team": 9, "price": 75, "ep": 140, "form": 6.2, "xG": 8.0, "xA": 2.0, "ict_index": 14.0, "availability": 1},
            {"id": 27, "web_name": "Havertz", "name": "Kai Havertz", "pos": 4, "team": 3, "price": 80, "ep": 160, "form": 7.0, "xG": 9.0, "xA": 3.0, "ict_index": 16.0, "availability": 1},
            {"id": 28, "web_name": "Nunez", "name": "Darwin Nunez", "pos": 4, "team": 2, "price": 75, "ep": 130, "form": 5.8, "xG": 10.0, "xA": 3.0, "ict_index": 15.5, "availability": 1},
            {"id": 29, "web_name": "Solanke", "name": "Dominic Solanke", "pos": 4, "team": 8, "price": 70, "ep": 145, "form": 6.5, "xG": 9.0, "xA": 2.0, "ict_index": 14.5, "availability": 1},
            {"id": 30, "web_name": "Calvert-Lewin", "name": "Dominic Calvert-Lewin", "pos": 4, "team": 5, "price": 60, "ep": 100, "form": 5.0, "xG": 6.0, "xA": 1.0, "ict_index": 10.0, "availability": 2},
        ],
        "element_types": [
            {"id": 1, "singular_name": "Goalkeeper", "singular_name_short": "GKP"},
            {"id": 2, "singular_name": "Defender", "singular_name_short": "DEF"},
            {"id": 3, "singular_name": "Midfielder", "singular_name_short": "MID"},
            {"id": 4, "singular_name": "Forward", "singular_name_short": "FWD"},
        ],
        "clubs": [
            {"id": 1, "name": "Manchester City"},
            {"id": 2, "name": "Liverpool"},
            {"id": 3, "name": "Arsenal"},
            {"id": 4, "name": "Aston Villa"},
            {"id": 5, "name": "Everton"},
            {"id": 6, "name": "Newcastle"},
            {"id": 7, "name": "Manchester United"},
            {"id": 8, "name": "Tottenham"},
            {"id": 9, "name": "Chelsea"},
            {"id": 10, "name": "Brighton"},
        ],
    }
