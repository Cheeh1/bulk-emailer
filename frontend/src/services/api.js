import axios from 'axios';

// Create axios instance with base URL
// Assuming backend runs on port 8000
const api = axios.create({
    baseURL: 'http://localhost:8000/api',
    headers: {
        'Content-Type': 'application/json',
    },
});

export const uploadLeads = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/leads', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const getTemplates = async () => {
    const response = await api.get('/templates');
    return response.data;
};

export const getTemplate = async (name) => {
    const response = await api.get(`/templates/${name}`);
    return response.data;
};

export const saveTemplate = async (name, content, subject) => {
    const response = await api.post('/templates', { name, content, subject });
    return response.data;
};

export const startSending = async (templateName) => {
    const response = await api.post('/send', { template_name: templateName });
    return response.data;
};

export const getStatus = async () => {
    const response = await api.get('/status');
    return response.data;
};

export default api;
