# Charity Tracking System Using Blockchain Technology

CharityChain is a blockchain-based charity donation platform that ensures **secure, transparent, and traceable donations**. It integrates **Flask**, **MySQL**, **Ethereum (Hardhat)**, **MetaMask**, and an **AI-based fraud detection system** to improve trust between donors and NGOs.

---

## 🚀 Features

- Secure user, NGO, and admin authentication
- Blockchain-based donation tracking
- MetaMask wallet integration
- AI-powered fraud detection
- Charity impact proof management
- Admin dashboard for NGO and donation management
- Real-time transaction history

---

## 🛠️ Tech Stack

| Layer | Technology |
|--------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| Blockchain | Solidity, Hardhat, Web3.py, MetaMask |
| AI | Scikit-learn (Gradient Boosting) |
| Security | JWT Authentication, bcrypt |

---

## 🏗️ System Architecture

| Component | Description |
|-----------|-------------|
| Frontend | User interface built with HTML, CSS, and JavaScript |
| Backend | Flask REST API for authentication and business logic |
| Database | MySQL stores users, NGOs, transactions, and reports |
| Blockchain | Ethereum smart contract records donation transactions |
| AI Module | Detects fraudulent activities and powers the chatbot |

---

## 📂 Project Structure

```
CharityTracking-System/
├── frontend/
├── backend/
├── blockchain/
├── ai_module/
├── logs/
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/CharityTracking-System.git
cd CharityTracking-System
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt

cd ../blockchain
npm install
```

### 3. Configure Database

- Create a MySQL database named **charitychain**
- Import the `backend/schema.sql` file

### 4. Start Hardhat Blockchain

```bash
cd blockchain
npx hardhat node
```

### 5. Deploy Smart Contract

```bash
npx hardhat run scripts/deploy.js --network localhost
```

### 6. Start Flask Backend

```bash
cd ../backend
python app.py
```

### 7. Run Frontend

Open `frontend/index.html` using **Live Server** or any local web server.

---

## 👥 Default Login

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| User | rahul | rahul123 |
| NGO | aarogya | aarogya123 |

---

## 📌 Future Enhancements

- IPFS-based document storage
- Live Ethereum network deployment
- Mobile application
- AI model improvements
- Multi-language support

---

## 📜 License

This project was developed as a **Final Year B.Tech Computer Engineering Project** for educational purposes.
