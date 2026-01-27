import React, { useState } from 'react';
import { Upload, FileType, CheckCircle, AlertCircle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { uploadLeads } from '../services/api';
import { cn } from '../lib/utils';

const UploadLeads = () => {
    const [dragActive, setDragActive] = useState(false);
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [status, setStatus] = useState(null); // success, error

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleFile(e.dataTransfer.files[0]);
        }
    };

    const handleChange = (e) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            handleFile(e.target.files[0]);
        }
    };

    const handleFile = (file) => {
        if (file.type === "text/csv") {
            setFile(file);
            setStatus(null);
        } else {
            setStatus({ type: 'error', message: 'Please upload a CSV file.' });
        }
    };

    const handleUpload = async () => {
        if (!file) return;

        setUploading(true);
        try {
            const res = await uploadLeads(file);
            setStatus({ type: 'success', message: `Successfully uploaded ${res.total_leads} leads.` });
            setFile(null);
        } catch (err) {
            console.error(err);
            setStatus({ type: 'error', message: 'Failed to upload leads. Please try again.' });
        } finally {
            setUploading(false);
        }
    };

    return (
        <Card className="max-w-xl mx-auto mt-8">
            <CardHeader>
                <CardTitle className="flex items-center gap-2">
                    <Upload className="w-5 h-5 text-primary" />
                    Upload Leads
                </CardTitle>
            </CardHeader>
            <CardContent>
                <div
                    className={cn(
                        "relative border-2 border-dashed rounded-xl p-8 transition-colors text-center cursor-pointer",
                        dragActive ? "border-primary bg-primary/10" : "border-white/10 hover:border-white/20",
                        file && "border-green-500/50 bg-green-500/5"
                    )}
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                    onClick={() => document.getElementById('file-upload').click()}
                >
                    <input
                        id="file-upload"
                        type="file"
                        className="hidden"
                        accept=".csv"
                        onChange={handleChange}
                    />

                    <div className="flex flex-col items-center gap-3">
                        {file ? (
                            <>
                                <div className="w-12 h-12 rounded-full bg-green-500/20 flex items-center justify-center">
                                    <FileType className="w-6 h-6 text-green-500" />
                                </div>
                                <div>
                                    <p className="font-medium text-white">{file.name}</p>
                                    <p className="text-sm text-text-muted">{(file.size / 1024).toFixed(1)} KB</p>
                                </div>
                            </>
                        ) : (
                            <>
                                <div className="w-12 h-12 rounded-full bg-primary/20 flex items-center justify-center">
                                    <Upload className="w-6 h-6 text-primary" />
                                </div>
                                <div>
                                    <p className="font-medium text-white">Click to upload or drag and drop</p>
                                    <p className="text-sm text-text-muted">CSV files only</p>
                                </div>
                            </>
                        )}
                    </div>
                </div>

                {status && (
                    <div className={cn(
                        "mt-4 p-3 rounded-lg flex items-center gap-2 text-sm",
                        status.type === 'success' ? "bg-green-500/10 text-green-500" : "bg-red-500/10 text-red-500"
                    )}>
                        {status.type === 'success' ? <CheckCircle className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
                        {status.message}
                    </div>
                )}

                {file && (
                    <div className="mt-6 flex justify-end">
                        <Button onClick={(e) => { e.stopPropagation(); handleUpload(); }} disabled={uploading}>
                            {uploading ? 'Uploading...' : 'Process Leads'}
                        </Button>
                    </div>
                )}
            </CardContent>
        </Card>
    );
};

export default UploadLeads;
