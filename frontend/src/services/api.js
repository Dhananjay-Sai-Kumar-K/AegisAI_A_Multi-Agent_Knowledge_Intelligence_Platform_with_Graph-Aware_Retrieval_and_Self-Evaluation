import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const sendQuery = async (query, searchEnabled = false) => {
    try {
        const response = await api.post('/query', {
            query: query,
            context_types: searchEnabled ? ['docs', 'graph', 'search'] : ['docs', 'graph'],
            constraints: { search_enabled: searchEnabled }
        });
        return response.data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
};

export const fetchGraph = async () => {
    try {
        const response = await api.get('/graph');
        return response.data;
    } catch (error) {
        console.error('Fetch Graph Error:', error);
        throw error;
    }
}

export default api;
