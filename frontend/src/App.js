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
                
                {/* Cargo Statistics with Container and Truck Info */}
                {costComparison?.cargo_summary && (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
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
                      <h4 className="font-semibold text-orange-800">Ocean Container</h4>
                      <p className="text-lg font-bold text-orange-600">{costComparison.cargo_summary.container_recommendation}</p>
                      <p className="text-sm text-orange-600">{costComparison.cargo_summary.container_utilization_percentage.toFixed(1)}% utilized</p>
                    </div>
                    <div className="bg-teal-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-teal-800">Land Transport</h4>
                      <p className="text-lg font-bold text-teal-600">{costComparison.cargo_summary.truck_recommendation}</p>
                      <p className="text-sm text-teal-600">{costComparison.cargo_summary.truck_utilization_percentage.toFixed(1)}% utilized</p>
                      <p className="text-xs text-teal-600">{formatCurrency(costComparison.cargo_summary.truck_cost_per_trip)} per trip</p>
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

        {activeTab === 'variables' && (
          <div className="space-y-6">
            {/* Configuration Header */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold">Variables & Settings Configuration</h2>
                <div className="space-x-2">
                  <button
                    onClick={resetConfiguration}
                    disabled={loading}
                    className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 disabled:opacity-50"
                  >
                    Reset to Default
                  </button>
                </div>
              </div>
              <p className="text-gray-600 mb-4">
                Update tax rates, freight costs, port fees, and other calculation variables. 
                Changes take effect immediately for new calculations.
              </p>
            </div>

            {/* Show loading or configuration form */}
            {!configuration ? (
              <div className="bg-white rounded-lg shadow-md p-6 text-center">
                <p className="text-gray-500">Loading configuration...</p>
              </div>
            ) : (
              <div className="space-y-6">
                <VariablesForm 
                  configuration={configuration} 
                  onUpdate={updateConfiguration}
                  loading={loading}
                />
              </div>
            )}

            {/* Configuration History */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-4">Configuration History</h3>
              {configHistory.length === 0 ? (
                <p className="text-gray-500">No configuration history available</p>
              ) : (
                <div className="space-y-2">
                  {configHistory.slice(0, 10).map((config) => (
                    <div key={config.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-md">
                      <div>
                        <span className={`font-medium ${config.is_active ? 'text-green-600' : 'text-gray-700'}`}>
                          {config.name}
                        </span>
                        {config.is_active && <span className="ml-2 bg-green-100 text-green-800 text-xs px-2 py-1 rounded">Active</span>}
                        <div className="text-sm text-gray-500">
                          Created: {new Date(config.created_date).toLocaleDateString()} | 
                          Updated: {new Date(config.updated_date).toLocaleDateString()}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// Variables Form Component
const VariablesForm = ({ configuration, onUpdate, loading }) => {
  const [formData, setFormData] = useState(configuration.tax_config || {});

  useEffect(() => {
    if (configuration && configuration.tax_config) {
      setFormData(configuration.tax_config);
    }
  }, [configuration]);

  const handleSubmit = (e) => {
    e.preventDefault();
    onUpdate(formData);
  };

  const updateValue = (path, value) => {
    const keys = path.split('.');
    const newData = { ...formData };
    let current = newData;
    
    for (let i = 0; i < keys.length - 1; i++) {
      if (!current[keys[i]]) current[keys[i]] = {};
      current = current[keys[i]];
    }
    
    current[keys[keys.length - 1]] = parseFloat(value) || 0;
    setFormData(newData);
  };

  const getValue = (path) => {
    const keys = path.split('.');
    let current = formData;
    for (const key of keys) {
      if (current && current[key] !== undefined) {
        current = current[key];
      } else {
        return 0;
      }
    }
    return current;
  };

  if (!formData || Object.keys(formData).length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6 text-center">
        <p className="text-gray-500">Loading configuration data...</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Import Duties Section */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Import Duties (%)</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-medium mb-3 text-green-700">EU Origin Products (Preferential Rates)</h4>
            <div className="space-y-3">
              {formData.import_duties?.eu_origin && Object.entries(formData.import_duties.eu_origin).map(([category, rate]) => (
                <div key={category} className="flex items-center gap-3">
                  <label className="w-32 text-sm font-medium text-gray-700 capitalize">
                    {category.replace('_', ' ')}:
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={rate}
                    onChange={(e) => updateValue(`import_duties.eu_origin.${category}`, e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-sm"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
              ))}
            </div>
          </div>
          <div>
            <h4 className="font-medium mb-3 text-blue-700">Non-EU Origin Products (Standard Rates)</h4>
            <div className="space-y-3">
              {formData.import_duties?.non_eu_origin && Object.entries(formData.import_duties.non_eu_origin).map(([category, rate]) => (
                <div key={category} className="flex items-center gap-3">
                  <label className="w-32 text-sm font-medium text-gray-700 capitalize">
                    {category.replace('_', ' ')}:
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={rate}
                    onChange={(e) => updateValue(`import_duties.non_eu_origin.${category}`, e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-sm"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Port Fees & Processing */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Port Fees & Processing (EUR)</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-medium mb-3">Landing Fees</h4>
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Cayenne Port:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('landing_fees.cayenne')}
                  onChange={(e) => updateValue('landing_fees.cayenne', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Paramaribo Port:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('landing_fees.paramaribo')}
                  onChange={(e) => updateValue('landing_fees.paramaribo', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
            </div>
          </div>
          <div>
            <h4 className="font-medium mb-3">Processing Fees</h4>
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Cayenne:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('processing_fees.cayenne')}
                  onChange={(e) => updateValue('processing_fees.cayenne', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Paramaribo:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('processing_fees.paramaribo')}
                  onChange={(e) => updateValue('processing_fees.paramaribo', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Transit Fee:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('processing_fees.transit_fee')}
                  onChange={(e) => updateValue('processing_fees.transit_fee', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Freight Rates */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Freight Rates</h3>
        <div className="space-y-4">
          <div>
            <h4 className="font-medium mb-3">Ocean Freight Rates (EUR per CBM / EUR per Ton)</h4>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              {formData.freight_rates && Object.entries(formData.freight_rates).filter(([key]) => key !== 'paramaribo_to_fg').map(([route, rates]) => (
                <div key={route} className="border border-gray-200 rounded p-4">
                  <h5 className="font-medium mb-2 capitalize">{route.replace(/_/g, ' ')}</h5>
                  <div className="space-y-2">
                    <div className="flex items-center gap-2">
                      <label className="text-xs text-gray-600 w-20">Per CBM:</label>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        value={rates.rate_per_cbm || 0}
                        onChange={(e) => updateValue(`freight_rates.${route}.rate_per_cbm`, e.target.value)}
                        className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                      />
                      <span className="text-xs text-gray-500">EUR</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <label className="text-xs text-gray-600 w-20">Per Ton:</label>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        value={rates.rate_per_ton || 0}
                        onChange={(e) => updateValue(`freight_rates.${route}.rate_per_ton`, e.target.value)}
                        className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                      />
                      <span className="text-xs text-gray-500">EUR</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          {/* Land Transport */}
          <div>
            <h4 className="font-medium mb-3">Land Transport (Paramaribo → Saint-Laurent-du-Maroni → FG)</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="flex items-center gap-3">
                <label className="text-sm font-medium text-gray-700">Rate per CBM:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('freight_rates.paramaribo_to_fg.rate_per_cbm')}
                  onChange={(e) => updateValue('freight_rates.paramaribo_to_fg.rate_per_cbm', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
              <div className="flex items-center gap-3">
                <label className="text-sm font-medium text-gray-700">Rate per Ton:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('freight_rates.paramaribo_to_fg.rate_per_ton')}
                  onChange={(e) => updateValue('freight_rates.paramaribo_to_fg.rate_per_ton', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
              <div className="flex items-center gap-3">
                <label className="text-sm font-medium text-gray-700">Base Cost:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={getValue('freight_rates.paramaribo_to_fg.base_cost')}
                  onChange={(e) => updateValue('freight_rates.paramaribo_to_fg.base_cost', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">EUR</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* VAT & Tax Settings - COMPLETE VERSION */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">VAT & Tax Settings</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <label className="w-40 text-sm font-medium text-gray-700">VAT Rate:</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={getValue('vat.standard_rate')}
                onChange={(e) => updateValue('vat.standard_rate', e.target.value)}
                className="flex-1 border border-gray-300 rounded-md px-3 py-2"
              />
              <span className="text-sm text-gray-500">%</span>
            </div>
            <div className="flex items-center gap-3">
              <label className="w-40 text-sm font-medium text-gray-700">EU Exemption Threshold:</label>
              <input
                type="number"
                step="0.01"
                min="0"
                value={getValue('vat.eu_exemption_threshold')}
                onChange={(e) => updateValue('vat.eu_exemption_threshold', e.target.value)}
                className="flex-1 border border-gray-300 rounded-md px-3 py-2"
              />
              <span className="text-sm text-gray-500">EUR</span>
            </div>
          </div>
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <label className="w-40 text-sm font-medium text-gray-700">EU Processing Discount:</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={getValue('processing_fees.eu_processing_discount')}
                onChange={(e) => updateValue('processing_fees.eu_processing_discount', e.target.value)}
                className="flex-1 border border-gray-300 rounded-md px-3 py-2"
              />
              <span className="text-sm text-gray-500">%</span>
            </div>
          </div>
        </div>
      </div>

      {/* RUF & DOM CONFIGURATION - COMPLETE SECTION */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">RUF & DOM Regional Benefits Configuration</h3>
        
        {/* Octroi de Mer Rates */}
        <div className="mb-6">
          <h4 className="font-medium mb-3 text-purple-700">Octroi de Mer Base Rates (%)</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h5 className="text-sm font-medium text-green-700 mb-2">EU Origin Products</h5>
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Base Rate:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="1"
                  value={getValue('octroi_de_mer.eu_origin.base_rate')}
                  onChange={(e) => updateValue('octroi_de_mer.eu_origin.base_rate', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">%</span>
              </div>
            </div>
            <div>
              <h5 className="text-sm font-medium text-blue-700 mb-2">Non-EU Origin Products</h5>
              <div className="flex items-center gap-3">
                <label className="w-32 text-sm font-medium text-gray-700">Base Rate:</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="1"
                  value={getValue('octroi_de_mer.non_eu_origin.base_rate')}
                  onChange={(e) => updateValue('octroi_de_mer.non_eu_origin.base_rate', e.target.value)}
                  className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                />
                <span className="text-sm text-gray-500">%</span>
              </div>
            </div>
          </div>
        </div>

        {/* RUF Regional Cooperation Benefits */}
        <div className="mb-6">
          <h4 className="font-medium mb-3 text-indigo-700">RUF Regional Cooperation Reductions (%)</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h5 className="text-sm font-medium text-green-700 mb-2">EU Origin Products</h5>
              <div className="space-y-2">
                <div className="flex items-center gap-3">
                  <label className="w-40 text-sm font-medium text-gray-700">RUF Reduction:</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={getValue('octroi_de_mer.eu_origin.ruf_regional_reduction')}
                    onChange={(e) => updateValue('octroi_de_mer.eu_origin.ruf_regional_reduction', e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
                <div className="flex items-center gap-3">
                  <label className="w-40 text-sm font-medium text-gray-700">Suriname Transit Bonus:</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={getValue('octroi_de_mer.eu_origin.transit_suriname_bonus')}
                    onChange={(e) => updateValue('octroi_de_mer.eu_origin.transit_suriname_bonus', e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
              </div>
            </div>
            <div>
              <h5 className="text-sm font-medium text-blue-700 mb-2">Non-EU Origin Products</h5>
              <div className="space-y-2">
                <div className="flex items-center gap-3">
                  <label className="w-40 text-sm font-medium text-gray-700">Article 349 Reduction:</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={getValue('octroi_de_mer.non_eu_origin.article_349_reduction')}
                    onChange={(e) => updateValue('octroi_de_mer.non_eu_origin.article_349_reduction', e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
                <div className="flex items-center gap-3">
                  <label className="w-40 text-sm font-medium text-gray-700">Suriname Transit Bonus:</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={getValue('octroi_de_mer.non_eu_origin.transit_suriname_bonus')}
                    onChange={(e) => updateValue('octroi_de_mer.non_eu_origin.transit_suriname_bonus', e.target.value)}
                    className="flex-1 border border-gray-300 rounded-md px-3 py-2"
                  />
                  <span className="text-sm text-gray-500">%</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* DOM Article 349 TFEU Explanation */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h5 className="font-medium text-blue-800 mb-2">Article 349 TFEU & DOM Benefits</h5>
          <div className="text-sm text-blue-700 space-y-1">
            <p>• <strong>DOM Status</strong>: French Guiana benefits from special EU considerations as overseas department</p>
            <p>• <strong>RUF Cooperation</strong>: Enhanced regional cooperation with neighboring countries like Suriname</p>
            <p>• <strong>Transit Benefits</strong>: Additional reductions when using regional transit routes</p>
            <p>• <strong>EU Products</strong>: Preferential treatment with reduced rates and processing discounts</p>
          </div>
        </div>
      </div>

      {/* Container & Truck Specifications */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Container & Truck Specifications</h3>
        
        {/* Ocean Containers */}
        <div className="mb-6">
          <h4 className="font-medium mb-3 text-blue-700">Ocean Container Specifications</h4>
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {formData.container_specs && Object.entries(formData.container_specs).map(([containerType, specs]) => (
              <div key={containerType} className="border border-gray-200 rounded p-4">
                <h5 className="font-medium mb-3 capitalize">{containerType.replace('_', ' ')}</h5>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Volume:</label>
                    <input
                      type="number"
                      step="0.1"
                      min="0"
                      value={specs.volume_cbm || 0}
                      onChange={(e) => updateValue(`container_specs.${containerType}.volume_cbm`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">CBM</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Max Weight:</label>
                    <input
                      type="number"
                      step="100"
                      min="0"
                      value={specs.max_weight_kg || 0}
                      onChange={(e) => updateValue(`container_specs.${containerType}.max_weight_kg`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">kg</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Truck Specifications for Land Transport */}
        <div>
          <h4 className="font-medium mb-3 text-green-700">Truck Specifications (Paramaribo → Saint-Laurent-du-Maroni → FG)</h4>
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            {formData.truck_specs && Object.entries(formData.truck_specs).map(([truckType, specs]) => (
              <div key={truckType} className="border border-green-200 rounded p-4 bg-green-50">
                <h5 className="font-medium mb-3 capitalize text-green-800">{truckType.replace('_', ' ')}</h5>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Volume:</label>
                    <input
                      type="number"
                      step="0.1"
                      min="0"
                      value={specs.volume_cbm || 0}
                      onChange={(e) => updateValue(`truck_specs.${truckType}.volume_cbm`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">CBM</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Max Weight:</label>
                    <input
                      type="number"
                      step="100"
                      min="0"
                      value={specs.max_weight_kg || 0}
                      onChange={(e) => updateValue(`truck_specs.${truckType}.max_weight_kg`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">kg</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Cost/Trip:</label>
                    <input
                      type="number"
                      step="10"
                      min="0"
                      value={specs.cost_per_trip || 0}
                      onChange={(e) => updateValue(`truck_specs.${truckType}.cost_per_trip`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">EUR</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-600 w-20">Length:</label>
                    <input
                      type="number"
                      step="0.1"
                      min="0"
                      value={specs.length_m || 0}
                      onChange={(e) => updateValue(`truck_specs.${truckType}.length_m`, e.target.value)}
                      className="flex-1 border border-gray-300 rounded px-2 py-1 text-sm"
                    />
                    <span className="text-xs text-gray-500">m</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
          
          {/* Truck Selection Logic Explanation */}
          <div className="mt-4 bg-green-50 border border-green-200 rounded-lg p-4">
            <h5 className="font-medium text-green-800 mb-2">Truck Selection Optimization</h5>
            <div className="text-sm text-green-700 space-y-1">
              <p>• <strong>Small Truck</strong>: Cost-effective for light, compact cargo (electronics, jewelry)</p>
              <p>• <strong>Medium Truck</strong>: Balanced option for mixed cargo loads</p>
              <p>• <strong>Large Truck</strong>: Efficient for heavy, dense cargo (machinery, food products)</p>
              <p>• <strong>Flatbed Truck</strong>: Specialized for oversized cargo (vehicles, large machinery)</p>
              <p>• System automatically selects optimal truck based on cargo dimensions and weight</p>
            </div>
          </div>
        </div>
      </div>

      {/* Submit Button */}
      <div className="text-center">
        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white px-8 py-3 rounded-md hover:bg-blue-700 disabled:opacity-50 font-medium"
        >
          {loading ? 'Updating Configuration...' : 'Save Configuration'}
        </button>
      </div>
    </form>
  );
};

export default App;