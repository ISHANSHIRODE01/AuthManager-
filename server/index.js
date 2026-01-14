const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

// Basic Route
app.get('/', (req, res) => {
    res.send('AuthManager API is running');
});

// MongoDB Connection
// Connect to MongoDB (ensure you have a .env file with MONGO_URI)
const mongoUri = process.env.MONGO_URI || 'mongodb://localhost:27017/authmanager';
mongoose.connect(mongoUri)
.then(() => console.log('MongoDB connected'))
.catch(err => console.log('MongoDB connection error:', err));

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
