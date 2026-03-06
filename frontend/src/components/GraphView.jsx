import { useState, useEffect } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { fetchGraph } from '../services/api';
import { Loader2, RefreshCw } from 'lucide-react';

const GraphView = () => {
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    const [loading, setLoading] = useState(true);

    const loadGraph = async () => {
        setLoading(true);
        try {
            const data = await fetchGraph();
            setGraphData(data);
        } catch (error) {
            console.error("Failed to load graph", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadGraph();
    }, []);

    return (
        <div className="w-full h-full relative bg-background overflow-hidden p-4">
            <div className="absolute top-8 left-8 z-10">
                <h3 className="text-xl font-bold mb-2">Knowledge Graph</h3>
                <p className="text-sm text-muted">Visualizing relational entities extracted from documents.</p>
            </div>

            <button
                onClick={loadGraph}
                className="absolute top-8 right-8 z-10 p-2 bg-surface border border-border rounded-lg hover:bg-white/5 transition-colors"
                title="Refresh Graph"
            >
                <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
            </button>

            {loading ? (
                <div className="flex flex-col items-center justify-center h-full gap-4">
                    <Loader2 className="w-8 h-8 animate-spin text-primary" />
                    <span className="text-muted text-sm">Traversing Knowledge Graph...</span>
                </div>
            ) : (
                <div className="w-full h-full border border-border rounded-2xl bg-surface/30 backdrop-blur-sm overflow-hidden">
                    <ForceGraph2D
                        graphData={graphData}
                        nodeAutoColorBy="type"
                        nodeLabel="id"
                        linkLabel="label"
                        linkDirectionalArrowLength={3.5}
                        linkDirectionalArrowRelPos={1}
                        linkCurvature={0.25}
                        nodeCanvasObject={(node, ctx, globalScale) => {
                            const label = node.id;
                            const fontSize = 12 / globalScale;
                            ctx.font = `${fontSize}px Sans-Serif`;
                            const textWidth = ctx.measureText(label).width;
                            const bckgDimensions = [textWidth, fontSize].map(n => n + fontSize * 0.2); // some padding

                            ctx.fillStyle = 'rgba(255, 255, 255, 0.8)';
                            ctx.fillRect(node.x - bckgDimensions[0] / 2, node.y - bckgDimensions[1] / 2, ...bckgDimensions);

                            ctx.textAlign = 'center';
                            ctx.textBaseline = 'middle';
                            ctx.fillStyle = node.color;
                            ctx.fillText(label, node.x, node.y);

                            node.__bckgDimensions = bckgDimensions; // to use in nodePointerAreaPaint
                        }}
                        nodePointerAreaPaint={(node, color, ctx) => {
                            ctx.fillStyle = color;
                            const bckgDimensions = node.__bckgDimensions;
                            bckgDimensions && ctx.fillRect(node.x - bckgDimensions[0] / 2, node.y - bckgDimensions[1] / 2, ...bckgDimensions);
                        }}
                    />
                </div>
            )}
        </div>
    );
};

export default GraphView;
