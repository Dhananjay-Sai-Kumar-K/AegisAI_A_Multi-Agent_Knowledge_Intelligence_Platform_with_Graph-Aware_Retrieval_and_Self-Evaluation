import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const sendQuery = async (query) => {
    try {
        const response = await api.post('/query', {
            query: query,
            context_types: ['docs', 'graph'], // Default to both
            constraints: {}
        });
        return response.data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
};

export default api;
