import React, { useState, useEffect } from 'react';
import { Mail, Plus, Save, Edit2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { getTemplates, saveTemplate, getTemplate } from '../services/api';

const TemplateManager = () => {
    const [templates, setTemplates] = useState([]);
    const [selectedTemplate, setSelectedTemplate] = useState(null);
    const [content, setContent] = useState('');
    const [subject, setSubject] = useState(''); // Assuming logic to separate later
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        loadTemplates();
    }, []);

    const loadTemplates = async () => {
        try {
            const data = await getTemplates();
            setTemplates(data);
        } catch (err) {
            console.error("Failed to load templates", err);
        }
    };

    const handleSelect = async (name) => {
        setLoading(true);
        try {
            const data = await getTemplate(name);
            setSelectedTemplate(name);
            setContent(data.content);
            // For now, subject is inside content or handled by backend parsing?
            // Since existing backend just reads file, we'll edit raw HTML.
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        if (!selectedTemplate) return;
        setLoading(true);
        try {
            await saveTemplate(selectedTemplate, content, subject);
            alert('Template saved!');
        } catch (err) {
            console.error(err);
            alert('Failed to save');
        } finally {
            setLoading(false);
        }
    };

    const handleCreateNew = () => {
        const name = prompt("Enter new template file name (without .html):");
        if (name) {
            setSelectedTemplate(name);
            setContent("<html>\n<body>\n  <p>Hello {{Name}},</p>\n</body>\n</html>");
            setTemplates([...templates, { name }]);
        }
    }

    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 h-[600px]">
            <Card className="col-span-1 border-r border-white/10">
                <CardHeader className="flex flex-row items-center justify-between">
                    <CardTitle className="flex items-center gap-2 text-lg">
                        <Mail className="w-5 h-5 text-primary" />
                        Templates
                    </CardTitle>
                    <Button size="sm" variant="ghost" onClick={handleCreateNew}>
                        <Plus className="w-4 h-4" />
                    </Button>
                </CardHeader>
                <CardContent className="overflow-y-auto max-h-[500px]">
                    <div className="space-y-2">
                        {templates.map((tmpl) => (
                            <div
                                key={tmpl.name}
                                onClick={() => handleSelect(tmpl.name)}
                                className={`p-3 rounded-lg cursor-pointer transition-colors flex items-center justify-between group ${selectedTemplate === tmpl.name ? 'bg-primary/20 text-white' : 'hover:bg-white/5 text-text-muted'}`}
                            >
                                <span className="font-medium">{tmpl.name}</span>
                                <Edit2 className={`w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity`} />
                            </div>
                        ))}
                    </div>
                </CardContent>
            </Card>

            <Card className="col-span-1 md:col-span-2 flex flex-col">
                <CardHeader>
                    <CardTitle className="flex justify-between items-center">
                        <span>{selectedTemplate || 'Select a template'}</span>
                        {selectedTemplate && (
                            <Button onClick={handleSave} disabled={loading} size="sm">
                                <Save className="w-4 h-4 mr-2" />
                                Save Changes
                            </Button>
                        )}
                    </CardTitle>
                </CardHeader>
                <CardContent className="flex-1 flex flex-col">
                    {selectedTemplate ? (
                        <textarea
                            className="flex-1 w-full bg-black/30 border border-white/10 rounded-lg p-4 font-mono text-sm text-white resize-none focus:ring-1 focus:ring-primary outline-none"
                            value={content}
                            onChange={(e) => setContent(e.target.value)}
                            spellCheck={false}
                        />
                    ) : (
                        <div className="flex-1 flex items-center justify-center text-text-muted">
                            Select a template to edit
                        </div>
                    )}
                </CardContent>
            </Card>
        </div>
    );
};

export default TemplateManager;
