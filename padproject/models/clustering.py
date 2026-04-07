import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier, LocalOutlierFactor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import silhouette_score, confusion_matrix
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

class AnomalyDetectionModels:
    def __init__(self, config=None):
        """
        Initialize anomaly detection models with configuration.
        
        Parameters:
        -----------
        config : dict, optional
            Configuration dictionary with model hyperparameters
        """
        if config is None:
            config = {}
        
        # Get hyperparameters from config or use defaults
        n_clusters = config.get('models.kmeans.n_clusters', 3)
        n_init = config.get('models.kmeans.n_init', 10)
        eps = config.get('models.dbscan.eps', 0.5)
        min_samples = config.get('models.dbscan.min_samples', 5)
        contamination = config.get('models.isolation_forest.contamination', 0.1)
        n_estimators = config.get('models.isolation_forest.n_estimators', 100)
        lof_n_neighbors = config.get('models.lof.n_neighbors', 20)
        
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=n_init)
        self.dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
        self.isolation_forest = IsolationForest(contamination=contamination, random_state=42, n_estimators=n_estimators)
        self.lof = LocalOutlierFactor(contamination=contamination, n_neighbors=lof_n_neighbors)
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=0.95)  # Keep 95% of variance
        
    def detect_anomalies_kmeans(self, X):
        """
        Detect anomalies using K-means clustering with advanced features.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Anomaly labels (-1 for anomalies, 1 for normal)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit K-means
        labels = self.kmeans.fit_predict(X_reduced)
        
        # Calculate distances to cluster centers
        distances = np.min([np.linalg.norm(X_reduced - center, axis=1) 
                          for center in self.kmeans.cluster_centers_], axis=0)
        
        # Calculate silhouette score for dynamic thresholding
        try:
            sil_score = silhouette_score(X_reduced, labels)
            threshold = np.percentile(distances, 95 - sil_score * 10)
        except:
            threshold = np.percentile(distances, 95)
        
        # Mark points with high distances as anomalies
        anomaly_labels = np.ones(len(X))
        anomaly_labels[distances > threshold] = -1
        
        return anomaly_labels
    
    def detect_anomalies_dbscan(self, X):
        """
        Detect anomalies using DBSCAN with adaptive parameters.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Anomaly labels (-1 for anomalies, 1 for normal)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit DBSCAN
        labels = self.dbscan.fit_predict(X_reduced)
        
        # DBSCAN labels -1 as noise points (anomalies)
        anomaly_labels = np.ones(len(X))
        anomaly_labels[labels == -1] = -1
        
        return anomaly_labels
    
    def detect_anomalies_isolation_forest(self, X):
        """
        Detect anomalies using Isolation Forest with ensemble approach.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Anomaly labels (-1 for anomalies, 1 for normal)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit Isolation Forest
        return self.isolation_forest.fit_predict(X_reduced)
    
    def detect_anomalies_lof(self, X):
        """
        Detect anomalies using Local Outlier Factor.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Anomaly labels (-1 for anomalies, 1 for normal)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit and predict with LOF
        return self.lof.fit_predict(X_reduced)
    
    def detect_anomalies_ensemble(self, X):
        """
        Detect anomalies using ensemble of multiple methods.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Anomaly labels (-1 for anomalies, 1 for normal)
        """
        # Get predictions from all methods
        kmeans_pred = self.detect_anomalies_kmeans(X)
        dbscan_pred = self.detect_anomalies_dbscan(X)
        iso_forest_pred = self.detect_anomalies_isolation_forest(X)
        lof_pred = self.detect_anomalies_lof(X)
        
        # Combine predictions (majority voting)
        ensemble_pred = np.zeros(len(X))
        for i in range(len(X)):
            votes = [kmeans_pred[i], dbscan_pred[i], iso_forest_pred[i], lof_pred[i]]
            ensemble_pred[i] = -1 if sum(v == -1 for v in votes) >= 2 else 1
        
        return ensemble_pred
    
    def get_cluster_centers(self):
        """
        Get cluster centers from K-means.
        
        Returns:
        --------
        numpy.ndarray
            Cluster centers
        """
        return self.kmeans.cluster_centers_
    
    def get_dbscan_labels(self):
        """
        Get DBSCAN cluster labels.
        
        Returns:
        --------
        numpy.ndarray
            DBSCAN cluster labels
        """
        return self.dbscan.labels_

class AttackDetectionModels:
    def __init__(self, config=None):
        """
        Initialize attack detection models with configuration.
        
        Parameters:
        -----------
        config : dict, optional
            Configuration dictionary with model hyperparameters
        """
        if config is None:
            config = {}
        
        # Get hyperparameters from config or use defaults
        n_neighbors = config.get('models.knn.n_neighbors', 5)
        weights = config.get('models.knn.weights', 'distance')
        eps = config.get('models.dbscan.eps', 0.5)
        min_samples = config.get('models.dbscan.min_samples', 5)
        contamination = config.get('models.isolation_forest.contamination', 0.1)
        n_estimators = config.get('models.isolation_forest.n_estimators', 100)
        rf_n_estimators = config.get('models.random_forest.n_estimators', 100)
        rf_max_depth = config.get('models.random_forest.max_depth', 10)
        rf_min_samples_split = config.get('models.random_forest.min_samples_split', 2)
        zscore_threshold = config.get('models.zscore.threshold', 3.0)
        
        self.knn = KNeighborsClassifier(n_neighbors=n_neighbors, weights=weights)
        self.dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
        self.isolation_forest = IsolationForest(contamination=contamination, random_state=42, n_estimators=n_estimators)
        self.rf = RandomForestClassifier(
            n_estimators=rf_n_estimators, 
            max_depth=rf_max_depth, 
            min_samples_split=rf_min_samples_split,
            random_state=42
        )
        self.zscore_threshold = zscore_threshold
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=0.95)
        
    def detect_attacks_knn(self, X_train, y_train, X_test):
        """
        Detect attacks using K-Nearest Neighbors.
        
        Parameters:
        -----------
        X_train : array-like
            Training features
        y_train : array-like
            Training labels
        X_test : array-like
            Test features to predict on
            
        Returns:
        --------
        tuple
            (predictions, probabilities)
        """
        # Scale the data
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train KNN model
        knn = KNeighborsClassifier(n_neighbors=5, weights='distance')
        knn.fit(X_train_scaled, y_train)
        
        # Make predictions and get probabilities
        predictions = knn.predict(X_test_scaled)
        probabilities = knn.predict_proba(X_test_scaled)
        
        return predictions, probabilities
    
    def detect_attacks_dbscan(self, X):
        """
        Detect attacks using DBSCAN with adaptive parameters.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        tuple
            (attack_labels, metrics_dict)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit DBSCAN
        labels = self.dbscan.fit_predict(X_reduced)
        
        # Calculate additional metrics for visualization
        metrics = {}
        
        # Basic clustering metrics
        metrics['confusion_matrix'] = confusion_matrix(labels == -1, labels != -1)
        metrics['true_positives'] = np.sum((labels == -1) & (labels != -1))
        metrics['true_negatives'] = np.sum((labels != -1) & (labels == -1))
        metrics['false_positives'] = np.sum((labels == -1) & (labels == -1))
        metrics['false_negatives'] = np.sum((labels != -1) & (labels == -1))
        metrics['misclassified'] = metrics['false_positives'] + metrics['false_negatives']
        
        # Calculate silhouette scores
        try:
            metrics['silhouette_scores'] = silhouette_score(X_reduced, labels)
        except:
            metrics['silhouette_scores'] = 0
        
        # Calculate feature importance based on PCA components
        metrics['feature_importance'] = np.abs(self.pca.components_).mean(axis=0)
        
        # Calculate cluster sizes
        unique_labels, counts = np.unique(labels, return_counts=True)
        metrics['cluster_sizes'] = dict(zip(unique_labels, counts))
        
        # DBSCAN labels -1 as noise points (attacks)
        attack_labels = np.zeros(len(X))
        attack_labels[labels == -1] = 1
        
        return attack_labels, metrics
    
    def detect_attacks_isolation_forest(self, X):
        """
        Detect attacks using Isolation Forest with ensemble approach.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Attack labels (0 for normal, 1 for attack)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit Isolation Forest
        labels = self.isolation_forest.fit_predict(X_reduced)
        
        # Convert labels (1 for normal, -1 for attack) to (0 for normal, 1 for attack)
        attack_labels = (labels == -1).astype(int)
        
        return attack_labels
    
    def detect_attacks_random_forest(self, X, y):
        """
        Detect attacks using Random Forest with feature importance.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
        y : numpy.ndarray
            Target labels
            
        Returns:
        --------
        tuple
            (predictions, probabilities, feature_importance)
        """
        # Split data for training
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale and reduce dimensionality
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        X_train_reduced = self.pca.fit_transform(X_train_scaled)
        X_test_reduced = self.pca.transform(X_test_scaled)
        
        # Train and predict
        self.rf.fit(X_train_reduced, y_train)
        
        # Get predictions with probabilities
        train_probs = self.rf.predict_proba(X_train_reduced)
        test_probs = self.rf.predict_proba(X_test_reduced)
        
        # Get predictions
        train_predictions = self.rf.predict(X_train_reduced)
        test_predictions = self.rf.predict(X_test_reduced)
        
        # Combine predictions maintaining order
        full_predictions = np.zeros(len(X))
        full_predictions[:len(X_train)] = train_predictions
        full_predictions[len(X_train):] = test_predictions
        
        # Combine probabilities
        full_probabilities = np.zeros((len(X), 2))
        full_probabilities[:len(X_train)] = train_probs
        full_probabilities[len(X_train):] = test_probs
        
        # Get feature importance
        feature_importance = self.rf.feature_importances_
        
        return full_predictions, full_probabilities, feature_importance
    
    def detect_attacks_lof(self, X):
        """
        Detect attacks using Local Outlier Factor.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
            
        Returns:
        --------
        numpy.ndarray
            Attack labels (0 for normal, 1 for attack)
        """
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Fit and predict with LOF
        labels = self.lof.fit_predict(X_reduced)
        
        # Convert labels (-1 for anomalies, 1 for normal) to (1 for attack, 0 for normal)
        attack_labels = (labels == -1).astype(int)
        
        return attack_labels
    
    def detect_attacks_zscore(self, X, threshold=None):
        """
        Detect attacks using Z-score thresholding with advanced features.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
        threshold : float, optional
            Z-score threshold for anomaly detection
            
        Returns:
        --------
        numpy.ndarray
            Attack labels (0 for normal, 1 for attack)
        """
        if threshold is None:
            threshold = self.zscore_threshold
            
        # Scale and reduce dimensionality
        X_scaled = self.scaler.fit_transform(X)
        X_reduced = self.pca.fit_transform(X_scaled)
        
        # Calculate z-scores for each feature
        z_scores = np.abs(X_reduced)
        
        # Calculate feature-wise z-scores
        feature_z_scores = np.abs(X_scaled)
        
        # Mark points with any feature exceeding threshold as attacks
        attack_labels = np.any(z_scores > threshold, axis=1) | np.any(feature_z_scores > threshold, axis=1)
        attack_labels = attack_labels.astype(int)
        
        return attack_labels
    
    def detect_attacks_ensemble(self, X, y):
        """
        Detect attacks using ensemble of multiple methods with weighted voting.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Input data
        y : numpy.ndarray
            Target labels
            
        Returns:
        --------
        tuple
            (predictions, probabilities)
        """
        # Get predictions from all methods
        knn_pred, knn_proba = self.detect_attacks_knn(X, y, X)
        dbscan_pred, _ = self.detect_attacks_dbscan(X)
        iso_forest_pred = self.detect_attacks_isolation_forest(X)
        rf_pred, rf_proba, _ = self.detect_attacks_random_forest(X, y)
        lof_pred = self.detect_attacks_lof(X)
        zscore_pred = self.detect_attacks_zscore(X)
        
        # Combine predictions (weighted voting)
        ensemble_pred = np.zeros(len(X))
        ensemble_proba = np.zeros((len(X), 2))
        
        for i in range(len(X)):
            # Weight the votes based on method reliability
            weights = [0.25, 0.15, 0.20, 0.25, 0.10, 0.05]  # KNN, DBSCAN, IF, RF, LOF, Z-Score
            votes = [knn_pred[i], dbscan_pred[i], iso_forest_pred[i], rf_pred[i], lof_pred[i], zscore_pred[i]]
            
            # Weighted voting
            weighted_sum = sum(v * w for v, w in zip(votes, weights))
            ensemble_pred[i] = 1 if weighted_sum > 0.5 else 0
            
            # Combine probabilities (weighted average)
            if i < len(knn_proba) and i < len(rf_proba):
                ensemble_proba[i] = (0.25 * knn_proba[i] + 0.25 * rf_proba[i] + 
                                   0.5 * np.array([1 - weighted_sum, weighted_sum]))
        
        return ensemble_pred, ensemble_proba
    
    def get_dbscan_labels(self):
        """
        Get DBSCAN cluster labels.
        
        Returns:
        --------
        numpy.ndarray
            DBSCAN cluster labels
        """
        return self.dbscan.labels_
    
    def get_feature_importance(self):
        """
        Get feature importance from Random Forest.
        
        Returns:
        --------
        numpy.ndarray
            Feature importance scores
        """
        return self.rf.feature_importances_ if hasattr(self.rf, 'feature_importances_') else None 