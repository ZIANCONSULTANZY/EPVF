import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PRODUCT_CATEGORIES = {
  'electronics': 'Electronics',
  'fashion': 'Fashion',
  'jewelry': 'Jewelry',
  'food_supplements': 'Food & Supplements',
  'books': 'Books & Collectibles',
  'fruits_vegetables': 'Fruits & Vegetables',
  'vehicles': 'Vehicles',
  'machinery': 'Machinery',
  'other': 'Other'
};

function App() {
  const [products, setProducts] = useState([]);
  const [costComparison, setCostComparison] = useState(null);
  const [shipments, setShipments] = useState([]);
  const [configuration, setConfiguration] = useState(null);
  const [configHistory, setConfigHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('calculator');

  // Form state for new product
  const [newProduct, setNewProduct] = useState({
    name: '',
    category: 'electronics',
    weight_kg: '',
    value_eur: '',
    origin_country: '',
    hs_code: '',
    length_cm: '',
    width_cm: '',
    height_cm: '',
    quantity: 1
  });

  const [shipmentData, setShipmentData] = useState({
    origin_port: '',
    notes: ''
  });

  useEffect(() => {
    fetchShipments();
    fetchConfiguration();
  }, []);

  const fetchShipments = async () => {
    try {
      const response = await axios.get(`${API}/shipments`);
      setShipments(response.data);
    } catch (error) {
      console.error('Error fetching shipments:', error);
    }
  };

  const fetchConfiguration = async () => {
    try {
      const response = await axios.get(`${API}/configuration`);
      setConfiguration(response.data);
    } catch (error) {
      console.error('Error fetching configuration:', error);
    }
  };

  const fetchConfigHistory = async () => {
    try {
      const response = await axios.get(`${API}/configuration/history`);
      setConfigHistory(response.data);
    } catch (error) {
      console.error('Error fetching configuration history:', error);
    }
  };

  const updateConfiguration = async (updatedConfig) => {
    setLoading(true);
    try {
      await axios.post(`${API}/configuration`, updatedConfig);
      alert('Configuration updated successfully!');
      await fetchConfiguration();
      await fetchConfigHistory();
    } catch (error) {
      console.error('Error updating configuration:', error);
      alert('Error updating configuration. Please try again.');
    }
    setLoading(false);
  };

  const resetConfiguration = async () => {
    if (window.confirm('Are you sure you want to reset to default configuration?')) {
      setLoading(true);
      try {
        await axios.post(`${API}/configuration/reset`);
        alert('Configuration reset to default successfully!');
        await fetchConfiguration();
      } catch (error) {
        console.error('Error resetting configuration:', error);
        alert('Error resetting configuration. Please try again.');
      }
      setLoading(false);
    }
  };

  const addProduct = () => {
    if (!newProduct.name || !newProduct.value_eur || !newProduct.length_cm || !newProduct.width_cm || !newProduct.height_cm) {
      alert('Please fill in product name, value, and all dimensions');
      return;
    }

    const product = {
      ...newProduct,
      weight_kg: parseFloat(newProduct.weight_kg) || 0,
      value_eur: parseFloat(newProduct.value_eur),
      length_cm: parseFloat(newProduct.length_cm),
      width_cm: parseFloat(newProduct.width_cm),
      height_cm: parseFloat(newProduct.height_cm),
      quantity: parseInt(newProduct.quantity) || 1
    };

    setProducts([...products, product]);
    setNewProduct({
      name: '',
      category: 'electronics',
      weight_kg: '',
      value_eur: '',
      origin_country: '',
      hs_code: '',
      length_cm: '',
      width_cm: '',
      height_cm: '',
      quantity: 1
    });
  };

  const removeProduct = (index) => {
    setProducts(products.filter((_, i) => i !== index));
  };

  const calculateCosts = async () => {
    if (products.length === 0) {
      alert('Please add at least one product');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/calculate-costs`, products);
      setCostComparison(response.data);
    } catch (error) {
      console.error('Error calculating costs:', error);
      alert('Error calculating costs. Please try again.');
    }
    setLoading(false);
  };

  const createShipment = async () => {
    if (products.length === 0 || !shipmentData.origin_port) {
      alert('Please add products and specify origin port');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/shipments`, {
        products: products,
        origin_port: shipmentData.origin_port,
        notes: shipmentData.notes
      });
      
      alert('Shipment created successfully!');
      setProducts([]);
      setShipmentData({ origin_port: '', notes: '' });
      setCostComparison(null);
      fetchShipments();
      setActiveTab('shipments');
    } catch (error) {
      console.error('Error creating shipment:', error);
      alert('Error creating shipment. Please try again.');
    }
    setLoading(false);
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('fr-FR', {
      style: 'currency',
      currency: 'EUR'
    }).format(amount);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-blue-900 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold">French Guiana Import Optimizer</h1>
          <p className="mt-2 text-blue-200">Optimize import costs using DOM Article 349 TFEU benefits & Suriname transit</p>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex space-x-8">
            <button
              onClick={() => setActiveTab('calculator')}
              className={`py-4 px-2 border-b-2 font-medium text-sm ${
                activeTab === 'calculator'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              Cost Calculator
            </button>
            <button
              onClick={() => setActiveTab('shipments')}
              className={`py-4 px-2 border-b-2 font-medium text-sm ${
                activeTab === 'shipments'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              Shipment History
            </button>
            <button
              onClick={() => {
                setActiveTab('variables');
                fetchConfigHistory();
              }}
              className={`py-4 px-2 border-b-2 font-medium text-sm ${
                activeTab === 'variables'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              Variables & Settings
            </button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {activeTab === 'calculator' && (
          <div className="space-y-8">
            {/* Product Entry Form */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-semibold mb-4">Add Products with Dimensions</h2>
              
              {/* Basic Product Info */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
                <input
                  type="text"
                  placeholder="Product Name"
                  value={newProduct.name}
                  onChange={(e) => setNewProduct({ ...newProduct, name: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <select
                  value={newProduct.category}
                  onChange={(e) => setNewProduct({ ...newProduct, category: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                >
                  {Object.entries(PRODUCT_CATEGORIES).map(([key, label]) => (
                    <option key={key} value={key}>{label}</option>
                  ))}
                </select>
                <input
                  type="number"
                  placeholder="Value per unit (EUR)"
                  value={newProduct.value_eur}
                  onChange={(e) => setNewProduct({ ...newProduct, value_eur: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <input
                  type="text"
                  placeholder="Origin Country"
                  value={newProduct.origin_country}
                  onChange={(e) => setNewProduct({ ...newProduct, origin_country: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
              </div>

              {/* Dimensions and Quantity */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-4">
                <input
                  type="number"
                  placeholder="Weight per unit (kg)"
                  value={newProduct.weight_kg}
                  onChange={(e) => setNewProduct({ ...newProduct, weight_kg: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <input
                  type="number"
                  placeholder="Length (cm)"
                  value={newProduct.length_cm}
                  onChange={(e) => setNewProduct({ ...newProduct, length_cm: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <input
                  type="number"
                  placeholder="Width (cm)"
                  value={newProduct.width_cm}
                  onChange={(e) => setNewProduct({ ...newProduct, width_cm: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <input
                  type="number"
                  placeholder="Height (cm)"
                  value={newProduct.height_cm}
                  onChange={(e) => setNewProduct({ ...newProduct, height_cm: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
                <input
                  type="number"
                  placeholder="Quantity"
                  min="1"
                  value={newProduct.quantity}
                  onChange={(e) => setNewProduct({ ...newProduct, quantity: e.target.value })}
                  className="border border-gray-300 rounded-md px-3 py-2"
                />
              </div>

              <button
                onClick={addProduct}
                className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700"
              >
                Add Product
              </button>
            </div>

            {/* Products List with Cargo Visualization */}
            {products.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold mb-4">Cargo Summary ({products.length} product types)</h3>
                
                {/* Cargo Statistics */}
                {costComparison?.cargo_summary && (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                    <div className="bg-blue-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-blue-800">Total Units</h4>
                      <p className="text-2xl font-bold text-blue-600">{costComparison.cargo_summary.total_units}</p>
                    </div>
                    <div className="bg-green-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-green-800">Total Weight</h4>
                      <p className="text-2xl font-bold text-green-600">{costComparison.cargo_summary.total_weight_kg.toFixed(1)} kg</p>
                      <p className="text-sm text-green-600">Volumetric: {costComparison.cargo_summary.total_volumetric_weight_kg.toFixed(1)} kg</p>
                    </div>
                    <div className="bg-purple-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-purple-800">Total Volume</h4>
                      <p className="text-2xl font-bold text-purple-600">{costComparison.cargo_summary.total_volume_cbm.toFixed(2)} m³</p>
                    </div>
                    <div className="bg-orange-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-orange-800">Container</h4>
                      <p className="text-lg font-bold text-orange-600">{costComparison.cargo_summary.container_recommendation}</p>
                      <p className="text-sm text-orange-600">{costComparison.cargo_summary.container_utilization_percentage.toFixed(1)}% utilized</p>
                    </div>
                  </div>
                )}

                {/* Products List */}
                <div className="space-y-2">
                  {products.map((product, index) => {
                    const volume = (product.length_cm * product.width_cm * product.height_cm) / 1_000_000;
                    const totalWeight = product.weight_kg * product.quantity;
                    const totalValue = product.value_eur * product.quantity;
                    const volumetricWeight = volume * product.quantity * 167;
                    
                    return (
                      <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-md">
                        <div className="flex-1">
                          <div className="flex items-center gap-4">
                            <span className="font-medium">{product.name}</span>
                            <span className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded">
                              {PRODUCT_CATEGORIES[product.category]}
                            </span>
                            <span className="text-sm text-gray-600">
                              Qty: {product.quantity}
                            </span>
                          </div>
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-2 text-sm text-gray-600">
                            <div>
                              <span className="font-medium">Dimensions:</span> {product.length_cm}×{product.width_cm}×{product.height_cm}cm
                            </div>
                            <div>
                              <span className="font-medium">Weight:</span> {totalWeight.toFixed(1)}kg 
                              {volumetricWeight > totalWeight && <span className="text-orange-600"> (Vol: {volumetricWeight.toFixed(1)}kg)</span>}
                            </div>
                            <div>
                              <span className="font-medium">Volume:</span> {(volume * product.quantity).toFixed(3)}m³
                            </div>
                            <div>
                              <span className="font-medium">Value:</span> {formatCurrency(totalValue)}
                              {product.origin_country && (
                                <span className="ml-2 text-blue-600">from {product.origin_country}</span>
                              )}
                            </div>
                          </div>
                        </div>
                        <button
                          onClick={() => removeProduct(index)}
                          className="text-red-600 hover:text-red-800 ml-4"
                        >
                          Remove
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Shipment Info */}
            {products.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold mb-4">Shipment Information</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <input
                    type="text"
                    placeholder="Origin Port"
                    value={shipmentData.origin_port}
                    onChange={(e) => setShipmentData({ ...shipmentData, origin_port: e.target.value })}
                    className="border border-gray-300 rounded-md px-3 py-2"
                  />
                  <input
                    type="text"
                    placeholder="Notes (optional)"
                    value={shipmentData.notes}
                    onChange={(e) => setShipmentData({ ...shipmentData, notes: e.target.value })}
                    className="border border-gray-300 rounded-md px-3 py-2"
                  />
                </div>
              </div>
            )}

            {/* Calculate Button */}
            {products.length > 0 && (
              <div className="text-center space-x-4">
                <button
                  onClick={calculateCosts}
                  disabled={loading}
                  className="bg-green-600 text-white px-8 py-3 rounded-md hover:bg-green-700 disabled:opacity-50"
                >
                  {loading ? 'Calculating...' : 'Calculate Route Costs'}
                </button>
                {costComparison && (
                  <button
                    onClick={createShipment}
                    disabled={loading}
                    className="bg-blue-600 text-white px-8 py-3 rounded-md hover:bg-blue-700 disabled:opacity-50"
                  >
                    Create Shipment
                  </button>
                )}
              </div>
            )}

            {/* Cost Comparison Results */}
            {costComparison && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-xl font-semibold mb-6">Route Cost Comparison</h3>
                
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                  {/* Direct Route */}
                  <div className="border border-gray-200 rounded-lg p-4">
                    <h4 className="font-semibold text-gray-800 mb-3">Direct to Cayenne</h4>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span>Import Duties:</span>
                        <span>{formatCurrency(costComparison.direct_route.import_duty)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>VAT (20%):</span>
                        <span>{formatCurrency(costComparison.direct_route.vat || 0)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Octroi de Mer:</span>
                        <span>{formatCurrency(costComparison.direct_route.octroi_de_mer)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Freight Costs:</span>
                        <span>{formatCurrency(costComparison.direct_route.freight_cost || 0)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Landing Fees:</span>
                        <span>{formatCurrency(costComparison.direct_route.landing_fee)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Processing Fees:</span>
                        <span>{formatCurrency(costComparison.direct_route.processing_fee)}</span>
                      </div>
                      <div className="flex justify-between text-green-600">
                        <span>RUF/Article 349 Savings:</span>
                        <span>-{formatCurrency(costComparison.direct_route.article_349_savings)}</span>
                      </div>
                      <hr />
                      <div className="flex justify-between font-semibold text-lg">
                        <span>Total:</span>
                        <span>{formatCurrency(costComparison.direct_route.total_cost)}</span>
                      </div>
                    </div>
                  </div>

                  {/* Transit Route */}
                  <div className="border border-green-200 rounded-lg p-4 bg-green-50">
                    <h4 className="font-semibold text-gray-800 mb-3">Transit via Suriname</h4>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span>Import Duties:</span>
                        <span>{formatCurrency(costComparison.transit_route.import_duty)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>VAT (20%):</span>
                        <span>{formatCurrency(costComparison.transit_route.vat || 0)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Octroi de Mer:</span>
                        <span>{formatCurrency(costComparison.transit_route.octroi_de_mer)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Ocean Freight:</span>
                        <span>{formatCurrency((costComparison.transit_route.freight_cost || 0) - (costComparison.transit_route.land_transport_cost || 0))}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Land Transport (Paramaribo→FG):</span>
                        <span>{formatCurrency(costComparison.transit_route.land_transport_cost || 0)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Landing Fees (Paramaribo):</span>
                        <span>{formatCurrency(costComparison.transit_route.landing_fee)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Processing Fees:</span>
                        <span>{formatCurrency(costComparison.transit_route.processing_fee)}</span>
                      </div>
                      <div className="flex justify-between text-green-600">
                        <span>RUF/Regional Savings:</span>
                        <span>-{formatCurrency(costComparison.transit_route.article_349_savings)}</span>
                      </div>
                      <hr />
                      <div className="flex justify-between font-semibold text-lg">
                        <span>Total:</span>
                        <span>{formatCurrency(costComparison.transit_route.total_cost)}</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Savings Summary */}
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="text-center">
                    <h4 className="font-semibold text-lg mb-2">Optimization Results</h4>
                    <div className="text-2xl font-bold text-green-600 mb-2">
                      {costComparison.total_savings > 0 ? (
                        <>Save {formatCurrency(costComparison.total_savings)} ({costComparison.savings_percentage.toFixed(1)}%)</>
                      ) : (
                        <>Direct route is cheaper by {formatCurrency(Math.abs(costComparison.total_savings))}</>
                      )}
                    </div>
                    <p className="text-gray-700">
                      <span className="font-medium">Recommendation:</span> {costComparison.recommendation}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'shipments' && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-6">Shipment History</h2>
            {shipments.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No shipments created yet</p>
            ) : (
              <div className="space-y-4">
                {shipments.map((shipment) => (
                  <div key={shipment.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h3 className="font-semibold">{shipment.origin_port} → French Guiana</h3>
                        <p className="text-sm text-gray-600">
                          Created: {new Date(shipment.created_date).toLocaleDateString()}
                        </p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        shipment.selected_route === 'transit_suriname'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-blue-100 text-blue-800'
                      }`}>
                        {shipment.selected_route === 'transit_suriname' ? 'Transit Suriname' : 'Direct Cayenne'}
                      </span>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                      <div>
                        <span className="font-medium">Products:</span>
                        <div className="mt-1">
                          {shipment.products.slice(0, 3).map((product, idx) => (
                            <div key={idx} className="text-gray-600">
                              {product.name} ({formatCurrency(product.value_eur)})
                            </div>
                          ))}
                          {shipment.products.length > 3 && (
                            <div className="text-gray-500">+{shipment.products.length - 3} more</div>
                          )}
                        </div>
                      </div>
                      <div>
                        <span className="font-medium">Selected Route Cost:</span>
                        <div className="text-lg font-semibold text-green-600">
                          {formatCurrency(shipment.route_calculations[shipment.selected_route]?.total_cost || 0)}
                        </div>
                      </div>
                      <div>
                        <span className="font-medium">Potential Savings:</span>
                        <div className="text-lg font-semibold text-blue-600">
                          {shipment.route_calculations.transit_suriname?.savings_vs_direct > 0 
                            ? formatCurrency(shipment.route_calculations.transit_suriname.savings_vs_direct)
                            : 'N/A'}
                        </div>
                      </div>
                    </div>
                    {shipment.notes && (
                      <div className="mt-3 p-2 bg-gray-50 rounded text-sm">
                        <span className="font-medium">Notes:</span> {shipment.notes}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;