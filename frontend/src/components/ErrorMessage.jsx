function ErrorMessage({ message, onRetry }) {
  return (
    <div className="error-container" role="alert">
      <h3>Something went wrong</h3>

      <p>{message}</p>

      {onRetry && (
        <button
          className="primary-button"
          onClick={onRetry}
          type="button"
        >
          Retry
        </button>
      )}
    </div>
  )
}

export default ErrorMessage
